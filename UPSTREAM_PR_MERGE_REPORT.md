# Upstream PR Merge Report

Source: `sherlock-project/sherlock`

Target: `RE3CON/sherlock`

A PR is applied only if it does not modify `.github/workflows`, merges cleanly, and passes local smoke checks.

| PR | Title | Result |
|---:|---|---|

| #2959 | Dockerisation setup & static code analysis | merged |
| #2958 | fix: detect TikTok SlardarWAF to prevent false positives | merged |
| #2955 | fix: wrap float() in timeout_check with try/except for clean argparse error | merged |
| #2954 | fix: check query_time instead of response_time_s list in xlsx output | merged |
| #2953 | fix: improve WAF detection for 7Cups, Airliners, and Apple Discussions | skipped: conflict or merge failure |
| #2952 | feat: default to local data.json and introduce --update flag, and fix Windows test compatibility (#2896) | merged |
| #2951 | fix(minds): tighten detection to avoid false positives on 5xx (#2950) | merged |
| #2949 | Improve Ctrl+C responsiveness during future polling | skipped: conflict or merge failure |
| #2947 | Improve username URL encoding and fix Reddit verification page false positives | merged |
| #2946 | Keep request futures local to sherlock | skipped: conflict or merge failure |
| #2945 | karimsherlock | merged |
| #2941 | fix(xlsx): use query_time (not the list itself) for None check (#2891) | merged |
| #2940 | sites: include HTTP status + body snippet in data-fetch error | merged |
| #2935 | Add guns.lol | merged |
| #2934 | fix: add URL validation in summarize_site_validation.py | merged |
| #2933 | Sherlock V2: Performance Overhaul, 12 Verified New Sites, and Modern UI | skipped: conflict or merge failure |
| #2928 | Fix non-404 error responses incorrectly reported as Available | merged |
| #2927 | Clean-up Ctr + C shutdown | merged |
| #2926 | Add SoloTo data structure to JSON | merged |
| #2923 | fix: False Positive Remediation | merged |
| #2922 | fix: correct None check in xlsx response_time_s block (#2891) | merged |
| #2918 | fix: correct false negative for BoardGameGeek (#2803) | merged |
| #2917 | fix: correct false positive for GeeksForGeeks (#2782) | skipped: conflict or merge failure |
| #2916 | Update data.json: added SercretHitler.io (#2009) | merged |
| #2914 | Control + C Fails to cleanly stop sherlock #2756 | skipped: conflict or merge failure |
| #2913 | Refactor main() function to reduce its Cognitive Complexity | skipped: conflict or merge failure |
| #2911 | Refactor sherlock() to reduce complexity | skipped: conflict or merge failure |
| #2905 | fix: Refactor site-list generator for deterministic sorting, safer wr… | skipped: conflict or merge failure |
| #2903 | Fix: Update Instagram detection logic | merged |
| #2900 | Preserve site model input and fix XLSX output path | merged |
| #2894 | fix: resolve 10 bugs found in code review | skipped: conflict or merge failure |
| #2892 | fix: correct None check for query_time in xlsx response_time_s output | merged |
| #2889 | fix: 9 bug fixes — thread safety, error handling, mutable defaults | skipped: conflict or merge failure |
| #2888 | Add Flask Web UI (#321) | merged |
| #2887 | fix: sanitize subprocess call in sherlock_interactives.py | skipped: conflict or merge failure |
| #2886 | Add Poshmark | merged |
| #2885 | Fix code quality issues: silent exceptions, type hints, dead code | skipped: conflict or merge failure |
| #2884 | Fix: WAF Detection Improvements | skipped: conflict or merge failure |
| #2883 | feat: add optional web UI with live scan progress | merged |
| #2881 | chore: remove `stem` from dependencies | skipped: workflow files require manual review |
| #2880 | data: add Wallhaven | skipped: conflict or merge failure |
| #2879 | feat: migrate from poetry to uv | skipped: workflow files require manual review |
| #2878 | fix(site): detect missing Shelf profiles by message | merged |
| #2877 | feat: dynamic version | skipped: workflow files require manual review |
| #2876 | fix(cli): normalize invalid timeout parse errors | skipped: conflict or merge failure |
| #2875 | feat: use project section | skipped: workflow files require manual review |
| #2874 | style: enforce ruff format across codebase | skipped: conflict or merge failure |
| #2873 | feat: validate remote manifest against local schema at runtime | merged |
| #2871 | ensure pip is actually upgraded during Docker build | merged |
| #2869 | fix(docs): improve grammar and readability in removed-sites.md | merged |
| #2867 | fix: normalize invalid timeout parser errors | skipped: conflict or merge failure |
| #2865 | tests: avoid shell parsing in CLI helper | skipped: conflict or merge failure |
| #2863 | docs: fix wording in removed-sites notes | skipped: conflict or merge failure |
| #2861 | fix: detect 1337x invalid username response | skipped: conflict or merge failure |
| #2859 | feat: add --check-sites command for batch site validation | skipped: conflict or merge failure |
| #2857 | Restore Codementor | skipped: conflict or merge failure |
| #2856 | fix: resolve false positives for ArtStation, BoardGameGeek, and Envato Forum | skipped: conflict or merge failure |
| #2855 | fix: handle PermissionError when writing output files | skipped: conflict or merge failure |
| #2854 | fix: remove Discord target that always returns homepage URL | skipped: conflict or merge failure |
| #2852 | + Add some resource config for china. | skipped: conflict or merge failure |
| #2851 | feat: add duplicate entry detection to site validation CI | skipped: workflow files require manual review |
| #2850 | fix: upgrade site URLs from HTTP to HTTPS | merged |
| #2849 | Harden username URL handling and worker pool sizing in Sherlock core | skipped: conflict or merge failure |
| #2848 | fix: percent-encode username in URL to handle non-ASCII characters (fixes UnicodeDecodeError) | skipped: conflict or merge failure |
| #2847 | fix: cancel pending futures on SIGINT to prevent traceback on exit (Python 3.13+) | skipped: conflict or merge failure |
| #2846 | fix: pin 4 unpinned action(s) | skipped: workflow files require manual review |
| #2837 | Fix: resolve false positives for BoardGameGeek detection | skipped: conflict or merge failure |
| #2829 | Fix: False positive for Cracked.sh (#2818) | merged |
| #2827 | Update notify.py | skipped: conflict or merge failure |
| #2816 | AI integration for more efficient results | skipped: conflict or merge failure |
| #2814 | Fix Issue #2805 - Resolve Patched False Negatives | merged |
| #2813 | Keep GitHub Actions up to date with GitHub's Dependabot | merged |
| #2810 | Fix LibraryThing false negatives with Cloudflare bypass | skipped: conflict or merge failure |
| #2798 | feat: async engine with aiohttp for ~2x performance improvement | merged |
| #2796 | fix: XLSX response_time variable collision, folderoutput support, and notify counter | skipped: conflict or merge failure |
| #2793 | Add Lemon8 to supported sites | merged |
| #2792 | chore: Update outdated GitHub Actions versions | skipped: workflow files require manual review |
| #2789 | fix(sites): remediate false positive for Archive.org | merged |
| #2788 | Fix spelling error in documentation | skipped: conflict or merge failure |
| #2787 | Sync with main branch | skipped: conflict or merge failure |
| #2786 | Added Turkish sites: 1000Kitap, Eksi Sozluk, Uludag Sozluk, KizlarSor… | merged |
| #2785 | Fix Issue #2782 - Resolve GeeksForGeeks False Positives | skipped: conflict or merge failure |
| #2780 | Add crackmes.one | merged |
| #2775 | Add Salesforce | merged |
| #2774 | Add Percipio | merged |
| #2772 | Add Zoom | merged |
| #2771 | Update demo.png to show correct and updated screenshot | merged |
| #2770 | fixed readme to sherlock running using a different username (Issue #2768) | merged |
| #2769 | fix control C exit | skipped: conflict or merge failure |
| #2757 | Fix: clean exit when SIGINIT | skipped: conflict or merge failure |
| #2754 | feat: improves --output option | merged |
| #2744 | data: Add Pi-Hole Userspace support | merged |
| #2740 | Treat 403/429/503 as WAF for 'message' detection to avoid false CLAIM… | skipped: conflict or merge failure |
| #2739 | Fix: Prevent UnicodeDecodeError for usernames with accents | skipped: conflict or merge failure |
| #2731 | Fix: Handle UnicodeDecodeError on malformed redirects | merged |
| #2728 | Add Valorant (Tracker.gg) site support | skipped: conflict or merge failure |
| #2727 | Remove CodersRank from data.json and add to removed-sites.md (with corrected name) | merged |
| #2725 | Enhance Interactives class for CLI and file search | skipped: conflict or merge failure |
| #2713 | False Positive: Removing ArtStation | skipped: conflict or merge failure |
| #2712 | removing redundant code | merged |

## Summary

- Merged: 48
- Skipped: 52
- Skipped because of workflow-file permission limits: 7
- Base SHA: 6b28a9b868c7989f9d7547cdc9398094adf43760
- Final SHA before report commit: 3d44cd418415e35d36a6f60aba32a416d95f68fa
