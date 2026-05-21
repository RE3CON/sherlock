using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Reflection;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Documents;
using System.Windows.Input;
using System.Windows.Media;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

namespace sherlock_dotnet
{
    public partial class MainWindow : Window
    {
        private readonly HttpClient _httpClient;
        private Dictionary<string, JObject> _siteData = new Dictionary<string, JObject>();
        private CancellationTokenSource? _scanCts;
        private List<string> _searxInstances = new List<string>();

        public MainWindow()
        {
            InitializeComponent();

            // Setup HttpClient with common browser User-Agent
            var handler = new HttpClientHandler { AllowAutoRedirect = true };
            _httpClient = new HttpClient(handler);
            _httpClient.DefaultRequestHeaders.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36");
            _httpClient.Timeout = TimeSpan.FromSeconds(10);

            // Initialize log terminal
            LogSystem("System initialised. Native Sherlock Suite ready.");

            // Load Sherlock data.json directly on startup
            LoadSherlockData();
        }

        // ================= WINDOW MANAGEMENT =================
        private void Window_MouseDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left)
            {
                this.DragMove();
            }
        }

        private void BtnMinimize_Click(object sender, RoutedEventArgs e)
        {
            this.WindowState = WindowState.Minimized;
        }

        private void BtnClose_Click(object sender, RoutedEventArgs e)
        {
            this.Close();
        }

        // ================= CONSOLE LOGGER =================
        private void LogSystem(string message, string type = "INFO")
        {
            Dispatcher.Invoke(() =>
            {
                var run = new Run($"[{DateTime.Now:HH:mm:ss}] [{type}] {message}\n");
                if (type == "INFO") run.Foreground = new SolidColorBrush(Color.FromRgb(0, 240, 255)); // Cyan
                else if (type == "SUCCESS") run.Foreground = new SolidColorBrush(Color.FromRgb(57, 255, 20)); // Neon Green
                else if (type == "WARNING") run.Foreground = new SolidColorBrush(Color.FromRgb(234, 179, 8)); // Yellow
                else if (type == "ERROR") run.Foreground = new SolidColorBrush(Color.FromRgb(255, 0, 127)); // Neon Pink
                else run.Foreground = Brushes.LightGray;

                TxtConsoleLog.Document.Blocks.Add(new Paragraph(run));
                TxtConsoleLog.ScrollToEnd();
            });
        }

        private void LogScan(string message, string status)
        {
            Dispatcher.Invoke(() =>
            {
                var run = new Run(message + "\n");
                if (status == "HIT") run.Foreground = new SolidColorBrush(Color.FromRgb(57, 255, 20)); // Neon Green
                else if (status == "MISS") run.Foreground = Brushes.Gray;
                else if (status == "ERROR") run.Foreground = new SolidColorBrush(Color.FromRgb(255, 0, 127)); // Neon Pink
                else run.Foreground = Brushes.LightGray;

                TxtScanOutput.Document.Blocks.Add(new Paragraph(run));
                TxtScanOutput.ScrollToEnd();
            });
        }

        private void BtnClearLogs_Click(object sender, RoutedEventArgs e)
        {
            TxtConsoleLog.Document.Blocks.Clear();
            LogSystem("Logs cleared.");
        }

        // ================= SHERLOCK DATA & SCAN ENGINE =================
        private void LoadSherlockData()
        {
            try
            {
                string dataPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "data.json");
                string content = "";

                if (File.Exists(dataPath))
                {
                    LogSystem("Found external data.json in execution directory. Loading override...");
                    content = File.ReadAllText(dataPath);
                }
                else
                {
                    LogSystem("External data.json not found. Loading embedded database...");
                    var assembly = Assembly.GetExecutingAssembly();
                    string resourceName = "sherlock_dotnet.data.json";

                    using (Stream? stream = assembly.GetManifestResourceStream(resourceName))
                    {
                        if (stream == null)
                        {
                            LogSystem($"Embedded database resource '{resourceName}' not found!", "ERROR");
                            return;
                        }
                        using (StreamReader reader = new StreamReader(stream))
                        {
                            content = reader.ReadToEnd();
                        }
                    }
                }

                if (!string.IsNullOrEmpty(content))
                {
                    var root = JsonConvert.DeserializeObject<Dictionary<string, JToken>>(content);
                    if (root != null)
                    {
                        _siteData = new Dictionary<string, JObject>();
                        foreach (var kvp in root)
                        {
                            if (kvp.Value is JObject obj)
                            {
                                _siteData[kvp.Key] = obj;
                            }
                        }
                        LogSystem($"Loaded {_siteData.Count} targets successfully.", "SUCCESS");
                    }
                }
            }
            catch (Exception ex)
            {
                LogSystem($"Failed to load data.json: {ex.Message}", "ERROR");
            }
        }

        private async void BtnStartScan_Click(object sender, RoutedEventArgs e)
        {
            if (_scanCts != null)
            {
                // Cancel active scan
                _scanCts.Cancel();
                _scanCts = null;
                BtnStartScan.Content = "LAUNCH CRAWLER";
                LogSystem("Scan aborted by user.", "WARNING");
                return;
            }

            string username = TxtScanUsername.Text.Trim();
            if (string.IsNullOrEmpty(username))
            {
                MessageBox.Show("Please enter a username to crawl.", "Input Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            if (_siteData.Count == 0)
            {
                LoadSherlockData();
                if (_siteData.Count == 0)
                {
                    MessageBox.Show("Sites database (data.json) is not loaded.", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                    return;
                }
            }

            _scanCts = new CancellationTokenSource();
            BtnStartScan.Content = "ABORT CRAWL";
            TxtScanOutput.Document.Blocks.Clear();
            ScanProgress.Value = 0;
            
            LogSystem($"Starting direct scan for: {username}...", "INFO");
            LogScan($"[*] Target Alias: {username}", "INFO");
            LogScan($"[*] Commencing checks on {_siteData.Count} platforms...", "INFO");

            double timeout = 10;
            Dispatcher.Invoke(() => timeout = SliderTimeout.Value);
            var scanTimeout = TimeSpan.FromSeconds(timeout);

            int total = _siteData.Count;
            int current = 0;
            int hits = 0;

            var sem = new SemaphoreSlim(15); // Run up to 15 concurrent checks
            var tasks = _siteData.Select(async pair =>
            {
                if (_scanCts == null || _scanCts.IsCancellationRequested) return;

                await sem.WaitAsync();
                try
                {
                    if (_scanCts == null || _scanCts.IsCancellationRequested) return;

                    string siteName = pair.Key;
                    JObject info = pair.Value;

                    string urlTemplate = info["url"]?.ToString() ?? "";
                    if (string.IsNullOrEmpty(urlTemplate)) return;

                    string targetUrl = urlTemplate.Replace("{}", username);
                    string errorType = info["errorType"]?.ToString() ?? "status_code";
                    string errorMsg = info["errorMsg"]?.ToString() ?? "";
                    int errorCode = info["errorCode"]?.ToObject<int>() ?? 404;

                    using (var cts = CancellationTokenSource.CreateLinkedTokenSource(_scanCts.Token))
                    {
                        cts.CancelAfter(scanTimeout);

                        var req = new HttpRequestMessage(HttpMethod.Get, targetUrl);
                        req.Headers.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36");

                        var res = await _httpClient.SendAsync(req, cts.Token);

                        bool exists = false;
                        if (errorType == "status_code")
                        {
                            if ((int)res.StatusCode == 200) exists = true;
                            else if ((int)res.StatusCode != errorCode) exists = true; 
                        }
                        else if (errorType == "message")
                        {
                            string html = await res.Content.ReadAsStringAsync();
                            if (!string.IsNullOrEmpty(errorMsg) && !html.Contains(errorMsg))
                            {
                                exists = true;
                            }
                        }
                        else if (errorType == "response_url")
                        {
                            // If redirected to something else
                            string redirectedUrl = res.RequestMessage?.RequestUri?.ToString() ?? targetUrl;
                            if (redirectedUrl.Contains(username)) exists = true;
                        }

                        if (exists)
                        {
                            Interlocked.Increment(ref hits);
                            LogScan($"[+] {siteName}: {targetUrl}", "HIT");
                        }
                    }
                }
                catch (OperationCanceledException)
                {
                    // Timeout or manual abort
                }
                catch (Exception)
                {
                    // Ignore request failures to keep scanning
                }
                finally
                {
                    sem.Release();
                    int done = Interlocked.Increment(ref current);
                    Dispatcher.Invoke(() =>
                    {
                        ScanProgress.Value = ((double)done / total) * 100;
                    });
                }
            });

            try
            {
                await Task.WhenAll(tasks);
            }
            catch (Exception ex)
            {
                LogSystem($"Crawl error: {ex.Message}", "ERROR");
            }
            finally
            {
                LogSystem($"Crawl complete. Checked {current} targets. Found {hits} matches.", "SUCCESS");
                LogScan($"\n[*] Crawl finished. Matches found: {hits}", "SUCCESS");
                _scanCts = null;
                BtnStartScan.Content = "LAUNCH CRAWLER";
                ScanProgress.Value = 100;
            }
        }

        private void TxtScanUsername_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Enter)
            {
                BtnStartScan_Click(sender, e);
            }
        }

        // ================= SEARCH ENGINES & META SEARCH =================
        private void ComboSearchEngine_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (BorderMojeekOptions == null || BorderSearXNGInfo == null) return;

            string selected = (ComboSearchEngine.SelectedItem as ComboBoxItem)?.Content?.ToString() ?? "";

            if (selected.Contains("Mojeek"))
            {
                BorderMojeekOptions.Visibility = Visibility.Visible;
                BorderSearXNGInfo.Visibility = Visibility.Collapsed;
            }
            else if (selected.Contains("SearXNG"))
            {
                BorderMojeekOptions.Visibility = Visibility.Collapsed;
                BorderSearXNGInfo.Visibility = Visibility.Visible;
                var t = FetchSearxInstancesAsync();
            }
            else
            {
                BorderMojeekOptions.Visibility = Visibility.Collapsed;
                BorderSearXNGInfo.Visibility = Visibility.Collapsed;
            }
        }

        private async void BtnRefreshSearx_Click(object sender, RoutedEventArgs e)
        {
            await FetchSearxInstancesAsync();
        }

        private async Task FetchSearxInstancesAsync()
        {
            LogSystem("Contacting searx.space API for healthy servers...", "INFO");
            Dispatcher.Invoke(() => TxtSearxServers.Text = "[Fetching dynamic list...]");

            try
            {
                var response = await _httpClient.GetStringAsync("https://searx.space/data/instances.json");
                var obj = JsonConvert.DeserializeObject<JObject>(response);
                if (obj != null && obj["instances"] is JObject instances)
                {
                    var healthy = new List<Tuple<string, double>>();
                    foreach (var prop in instances.Properties())
                    {
                        string domain = prop.Name;
                        JToken value = prop.Value;
                        
                        // Filter criteria: online, response time, secure
                        bool isOnline = value["monitoring"]?["status"]?.ToString() == "success";
                        double? responseTime = value["monitoring"]?["metrics"]?["response_time"]?.ToObject<double>();

                        if (isOnline && responseTime.HasValue)
                        {
                            healthy.Add(new Tuple<string, double>(domain, responseTime.Value));
                        }
                    }

                    // Sort by response time (fastest first)
                    var sorted = healthy.OrderBy(h => h.Item2).Take(5).ToList();
                    _searxInstances = sorted.Select(s => s.Item1).ToList();

                    if (_searxInstances.Count > 0)
                    {
                        LogSystem($"Successfully fetched {_searxInstances.Count} active SearXNG nodes.", "SUCCESS");
                        Dispatcher.Invoke(() =>
                        {
                            TxtSearxServers.Text = string.Join("\n", _searxInstances.Select((inst, idx) => $"{idx + 1}. https://{inst}"));
                        });
                    }
                    else
                    {
                        throw new Exception("No active instances returned");
                    }
                }
            }
            catch (Exception ex)
            {
                LogSystem($"SearXNG instances check failed: {ex.Message}. Falling back to default servers.", "WARNING");
                _searxInstances = new List<string> { "searx.be", "searx.org", "priv.au" };
                Dispatcher.Invoke(() =>
                {
                    TxtSearxServers.Text = "1. https://searx.be\n2. https://searx.org\n3. https://priv.au (Fallback)";
                });
            }
        }

        private void BtnLaunchSearch_Click(object sender, RoutedEventArgs e)
        {
            string allWords = TxtSearchAllWords.Text.Trim();
            if (string.IsNullOrEmpty(allWords))
            {
                MessageBox.Show("The field 'ALL OF THESE WORDS' is mandatory.", "Input Required", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            string noneWords = TxtSearchNoneWords.Text.Trim();
            string site = TxtSearchSite.Text.Trim();
            string country = TxtSearchCountry.Text.Trim();

            string selectedEngine = (ComboSearchEngine.SelectedItem as ComboBoxItem)?.Content?.ToString() ?? "Google";
            string finalUrl = "";

            if (selectedEngine == "Google")
            {
                string q = allWords;
                if (!string.IsNullOrEmpty(noneWords)) q += " -" + string.Join(" -", noneWords.Split(' '));
                if (!string.IsNullOrEmpty(site)) q += $" site:{site}";
                
                finalUrl = $"https://www.google.com/search?q={Uri.EscapeDataString(q)}";
            }
            else if (selectedEngine == "Bing")
            {
                string q = allWords;
                if (!string.IsNullOrEmpty(noneWords)) q += " -" + string.Join(" -", noneWords.Split(' '));
                if (!string.IsNullOrEmpty(site)) q += $" site:{site}";

                finalUrl = $"https://www.bing.com/search?q={Uri.EscapeDataString(q)}";
            }
            else if (selectedEngine.Contains("Mojeek"))
            {
                // Build Mojeek advanced URL
                // Preferences format matching: mal=1&sst=1&cdate=1&t=40&lang=de&qss=Bing,Brave,DuckDuckGo,Ecosia,Google,Lilo,Metager,Qwant,Startpage,Swisscows,Yandex,Yep,You&date=1&size=1&newtab=1
                int maxResults = 40;
                string maxResContent = (ComboMojeekResults.SelectedItem as ComboBoxItem)?.Content?.ToString() ?? "40";
                int.TryParse(maxResContent, out maxResults);

                int cdate = ChkCrawlDate.IsChecked == true ? 1 : 0;
                int size = ChkDocSize.IsChecked == true ? 1 : 0;
                int date = ChkLastModified.IsChecked == true ? 1 : 0;

                string q = allWords;
                if (!string.IsNullOrEmpty(noneWords)) q += " -" + string.Join(" -", noneWords.Split(' '));
                if (!string.IsNullOrEmpty(site)) q += $" site:{site}";

                finalUrl = $"https://www.mojeek.com/search?q={Uri.EscapeDataString(q)}&mal=1&sst=1&cdate={cdate}&t={maxResults}&lang=de&qss=Bing,Brave,DuckDuckGo,Ecosia,Google,Lilo,Metager,Qwant,Startpage,Swisscows,Yandex,Yep,You&date={date}&size={size}&newtab=1";
            }
            else if (selectedEngine.Contains("SearXNG"))
            {
                string inst = _searxInstances.FirstOrDefault() ?? "searx.be";
                string q = allWords;
                if (!string.IsNullOrEmpty(noneWords)) q += " !" + string.Join(" !", noneWords.Split(' '));
                if (!string.IsNullOrEmpty(site)) q += $" site:{site}";

                finalUrl = $"https://{inst}/search?q={Uri.EscapeDataString(q)}";
            }
            else // DuckDuckGo / Brave
            {
                string q = allWords;
                if (!string.IsNullOrEmpty(noneWords)) q += " -" + string.Join(" -", noneWords.Split(' '));
                if (!string.IsNullOrEmpty(site)) q += $" site:{site}";

                finalUrl = $"https://duckduckgo.com/?q={Uri.EscapeDataString(q)}";
            }

            LogSystem($"Opening query link in default browser: {finalUrl}");
            try
            {
                Process.Start(new ProcessStartInfo(finalUrl) { UseShellExecute = true });
            }
            catch (Exception ex)
            {
                LogSystem($"Failed to launch browser: {ex.Message}", "ERROR");
                MessageBox.Show($"Could not open search link: {ex.Message}", "Launcher Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        // ================= UK COMPANIES HOUSE REGISTRY =================
        public class Company
        {
            public string Name { get; set; } = "";
            public string Number { get; set; } = "";
            public string Status { get; set; } = "";
            public string IncorporationDate { get; set; } = "";
            public string Address { get; set; } = "";
        }

        private async void BtnQueryCompany_Click(object sender, RoutedEventArgs e)
        {
            string queryName = TxtCompanyName.Text.Trim();
            string locationFilter = TxtCompanyLocation.Text.Trim();

            if (string.IsNullOrEmpty(queryName))
            {
                MessageBox.Show("Please enter a company name or number.", "Input Required", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            LogSystem($"Initiating UK Companies House registry query: {queryName}...");
            GridCompanies.ItemsSource = null;

            string apiKey = TxtSettingCompaniesKey.Text.Trim();
            List<Company> results = new List<Company>();

            try
            {
                if (!string.IsNullOrEmpty(apiKey))
                {
                    // Use API authentication (Basic auth: username = api_key, password = empty)
                    LogSystem("Using provided Companies House API authentication.");
                    string auth = Convert.ToBase64String(System.Text.Encoding.UTF8.GetBytes($"{apiKey}:"));
                    
                    var req = new HttpRequestMessage(HttpMethod.Get, $"https://api.company-information.service.gov.uk/search/companies?q={Uri.EscapeDataString(queryName)}");
                    req.Headers.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Basic", auth);

                    var res = await _httpClient.SendAsync(req);
                    if (res.IsSuccessStatusCode)
                    {
                        string json = await res.Content.ReadAsStringAsync();
                        var data = JsonConvert.DeserializeObject<JObject>(json);
                        if (data != null && data["items"] is JArray items)
                        {
                            foreach (var item in items)
                            {
                                string name = item["title"]?.ToString() ?? "";
                                string number = item["company_number"]?.ToString() ?? "";
                                string status = item["company_status"]?.ToString() ?? "";
                                string incDate = item["date_of_creation"]?.ToString() ?? "";
                                string addr = item["address"]?["address_line_1"]?.ToString() ?? "";
                                string loc = item["address"]?["locality"]?.ToString() ?? "";
                                if (!string.IsNullOrEmpty(loc)) addr += $", {loc}";

                                // Filter location if specified
                                if (!string.IsNullOrEmpty(locationFilter) && 
                                    !addr.Contains(locationFilter, StringComparison.OrdinalIgnoreCase))
                                {
                                    continue;
                                }

                                results.Add(new Company
                                {
                                    Name = name,
                                    Number = number,
                                    Status = status,
                                    IncorporationDate = incDate,
                                    Address = addr
                                });
                            }
                        }
                    }
                    else
                    {
                        throw new Exception($"API returned HTTP Code {res.StatusCode}");
                    }
                }
                else
                {
                    // Web scraping fallback
                    LogSystem("No API Key detected. Engaging web scraping engine...", "WARNING");
                    string url = $"https://find-and-update.company-information.service.gov.uk/search/companies?q={Uri.EscapeDataString(queryName)}";
                    string html = await _httpClient.GetStringAsync(url);

                    // Parse companies using regex
                    // Each result is in an <li> block containing:
                    // 1. Company Name and Link: <a href="/company/(\w+)" class="[^"]*">\s*([^<]+)\s*</a>
                    // 2. Metadata like status and company type: <p class="meta[^>]*"> ... </p>
                    // 3. Address details: <p class="[^"]*">\s*([^<]+)\s*</p>
                    
                    var liRegex = new Regex(@"<li class=""type-company"">[\s\S]*?<\/li>", RegexOptions.IgnoreCase);
                    var nameRegex = new Regex(@"<a href=""/company/(\w+)""[^>]*?>\s*([^<]+?)\s*<\/a>", RegexOptions.IgnoreCase);
                    var detailsRegex = new Regex(@"(\d{8}|\w\w\d{6})\s*-\s*([^-<]+)", RegexOptions.IgnoreCase);
                    var dateRegex = new Regex(@"incorporate[d]? on\s*([^<]+)", RegexOptions.IgnoreCase);
                    var addressRegex = new Regex(@"<p class="""">([^<]+)<\/p>", RegexOptions.IgnoreCase);

                    var matches = liRegex.Matches(html);
                    foreach (Match m in matches)
                    {
                        string block = m.Value;
                        string name = "";
                        string number = "";
                        string status = "active"; // fallback
                        string incDate = "N/A";
                        string address = "";

                        var nameMatch = nameRegex.Match(block);
                        if (nameMatch.Success)
                        {
                            number = nameMatch.Groups[1].Value.Trim();
                            name = System.Net.WebUtility.HtmlDecode(nameMatch.Groups[2].Value.Trim());
                        }

                        var detailsMatch = detailsRegex.Match(block);
                        if (detailsMatch.Success)
                        {
                            status = detailsMatch.Groups[2].Value.Trim().ToLower();
                        }

                        var dateMatch = dateRegex.Match(block);
                        if (dateMatch.Success)
                        {
                            incDate = dateMatch.Groups[1].Value.Trim();
                        }

                        var addrMatch = addressRegex.Match(block);
                        if (addrMatch.Success)
                        {
                            address = System.Net.WebUtility.HtmlDecode(addrMatch.Groups[1].Value.Trim());
                        }

                        // Filter location if specified
                        if (!string.IsNullOrEmpty(locationFilter) && 
                            !address.Contains(locationFilter, StringComparison.OrdinalIgnoreCase))
                        {
                            continue;
                        }

                        if (!string.IsNullOrEmpty(name))
                        {
                            results.Add(new Company
                            {
                                Name = name,
                                Number = number,
                                Status = status,
                                IncorporationDate = incDate,
                                Address = address
                            });
                        }
                    }
                }

                if (results.Count > 0)
                {
                    GridCompanies.ItemsSource = results;
                    LogSystem($"Successfully retrieved {results.Count} matching corporate records.", "SUCCESS");
                }
                else
                {
                    LogSystem("No matching corporate registries found.", "WARNING");
                    MessageBox.Show("No UK corporate registries found matching search filters.", "Registry Search", MessageBoxButton.OK, MessageBoxImage.Information);
                }
            }
            catch (Exception ex)
            {
                LogSystem($"Companies House lookup failed: {ex.Message}", "ERROR");
                MessageBox.Show($"Search error: {ex.Message}", "Search Failed", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        // ================= SAVE SETTINGS =================
        private void BtnSaveSettings_Click(object sender, RoutedEventArgs e)
        {
            LogSystem("Saving settings configuration...");
            MessageBox.Show("Settings saved successfully.", "Configuration Saved", MessageBoxButton.OK, MessageBoxImage.Information);
        }
    }
}