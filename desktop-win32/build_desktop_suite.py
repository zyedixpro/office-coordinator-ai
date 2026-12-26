import math
import subprocess
import zipfile
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import os
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
SDK_PKG = ROOT / "wv2_sdk" / "pkg"
OUT_DIR = ROOT / "dist" / "windows-exe"
ZIP_DIR = OUT_DIR / "shareable-zips"
BUILD_TMP = ROOT / "wv2_sdk" / "build_tmp"
SERVER_URL = os.environ.get("OFFICE_COORDINATOR_URL", "https://your-office-coordinator.pages.dev").rstrip("/")

OUT_DIR.mkdir(parents=True, exist_ok=True)
ZIP_DIR.mkdir(parents=True, exist_ok=True)
BUILD_TMP.mkdir(parents=True, exist_ok=True)


def create_liquid_glass_logo(primary_rgb, secondary_rgb, accent_rgb, badge_text: str, out_ico: Path) -> Image.Image:
    """Renders a 1024x1024 supersampled Apple macOS Tahoe Liquid Glass squircle icon and exports multi-res .ico."""
    S = 512
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 1. Soft ambient drop shadow
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    pad = 44
    radius = 112
    sd.rounded_rectangle([pad, pad + 14, S - pad, S - pad + 14], radius=radius, fill=(15, 23, 42, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas = Image.alpha_composite(canvas, shadow)

    # 2. Squircle mask
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([pad, pad, S - pad, S - pad], radius=radius, fill=255)

    # 3. Rich multi-stop diagonal liquid gradient base
    grad = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    px = grad.load()
    for y in range(pad, S - pad):
        ny = (y - pad) / float(S - 2 * pad)
        for x in range(pad, S - pad):
            nx = (x - pad) / float(S - 2 * pad)
            t1 = max(0.0, min(1.0, (nx * 0.65 + ny * 0.55)))
            r = primary_rgb[0] * (1 - t1) + secondary_rgb[0] * t1
            g = primary_rgb[1] * (1 - t1) + secondary_rgb[1] * t1
            b = primary_rgb[2] * (1 - t1) + secondary_rgb[2] * t1

            # Bottom-right aurora accent glow
            d_acc = math.hypot(nx - 0.82, ny - 0.80)
            if d_acc < 0.75:
                w = ((0.75 - d_acc) / 0.75) ** 1.7 * 0.68
                r = r * (1 - w) + accent_rgb[0] * w
                g = g * (1 - w) + accent_rgb[1] * w
                b = b * (1 - w) + accent_rgb[2] * w

            px[x, y] = (int(max(0, min(255, r))), int(max(0, min(255, g))), int(max(0, min(255, b))), 255)

    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    body.paste(grad, (0, 0), mask)

    # 4. Top-left refractive frosted glass sheen
    sheen = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sheen)
    shd.ellipse([pad - 40, pad - 95, S - pad + 40, pad + 185], fill=(255, 255, 255, 68))
    sheen = sheen.filter(ImageFilter.GaussianBlur(12))
    sheen_masked = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sheen_masked.paste(sheen, (0, 0), mask)
    body = Image.alpha_composite(body, sheen_masked)

    # 5. Inner translucent frosted glass orb
    orb = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    cx, cy = S // 2, S // 2 - 6
    orb_r = 128
    od.ellipse([cx - orb_r, cy - orb_r, cx + orb_r, cy + orb_r], fill=(255, 255, 255, 48), outline=(255, 255, 255, 175), width=5)
    # Inner specular highlight inside orb
    od.ellipse([cx - orb_r + 22, cy - orb_r + 16, cx + 26, cy - 18], fill=(255, 255, 255, 65))

    # 6. Crisp 4-point AI Star / Sparkle in center
    star = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    std = ImageDraw.Draw(star)
    sr = 74
    pts = []
    for i in range(8):
        ang = i * math.pi / 4.0
        rad = sr if i % 2 == 0 else sr * 0.27
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    std.polygon(pts, fill=(255, 255, 255, 250))
    # Small secondary sparkle dot
    std.ellipse([cx + 50, cy - 68, cx + 68, cy - 50], fill=(255, 255, 255, 235))

    body = Image.alpha_composite(body, orb)
    body = Image.alpha_composite(body, star)

    # 7. Crisp Role Pill Badge at bottom of squircle ("AI", "B1", "B2", "TM")
    if badge_text:
        bdg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bdg)
        bw, bh = 136, 54
        bx0, by0 = cx - bw // 2, S - pad - bh - 22
        bd.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=27, fill=(15, 23, 42, 175), outline=(255, 255, 255, 210), width=3)
        try:
            fnt = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
        except Exception:
            fnt = ImageFont.load_default()
        tb = bd.textbbox((0, 0), badge_text, font=fnt)
        tx = bx0 + (bw - (tb[2] - tb[0])) // 2
        ty = by0 + (bh - (tb[3] - tb[1])) // 2 - 4
        bd.text((tx, ty), badge_text, font=fnt, fill=(255, 255, 255, 255))
        body = Image.alpha_composite(body, bdg)

    # 8. Specular glass rim border around squircle
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle([pad, pad, S - pad, S - pad], radius=radius, outline=(255, 255, 255, 195), width=6)
    body = Image.alpha_composite(body, rim)

    final_img = Image.alpha_composite(canvas, body)
    final_256 = final_img.resize((256, 256), Image.Resampling.LANCZOS)
    final_256.save(
        out_ico,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    return final_256


APP_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<assembly manifestVersion="1.0" xmlns="urn:schemas-microsoft-com:asm.v1">
  <assemblyIdentity version="2.5.0.0" name="OfficeCoordinatorStudio.DesktopApp" type="win32"/>
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v2">
    <security>
      <requestedPrivileges xmlns="urn:schemas-microsoft-com:asm.v3">
        <requestedExecutionLevel level="asInvoker" uiAccess="false" />
      </requestedPrivileges>
    </security>
  </trustInfo>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1">
    <application>
      <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}" />
      <supportedOS Id="{1f676c76-80e1-4239-95bb-83d0f6d0da78}" />
      <supportedOS Id="{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}" />
      <supportedOS Id="{35138b9a-5d96-4fbd-8e2d-a2440225f93a}" />
    </application>
  </compatibility>
  <application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
      <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true/pm</dpiAware>
      <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2, PerMonitor</dpiAwareness>
    </windowsSettings>
  </application>
</assembly>
"""


CS_TEMPLATE = r"""
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Media;
using System.Net;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: AssemblyTitle("__APP_TITLE__")]
[assembly: AssemblyDescription("__APP_DESC__")]
[assembly: AssemblyConfiguration("")]
[assembly: AssemblyCompany("Office Coordinator AI Studio")]
[assembly: AssemblyProduct("Office Coordinator AI Desktop")]
[assembly: AssemblyCopyright("Copyright (c) 2026 Office Coordinator AI Studio")]
[assembly: AssemblyTrademark("")]
[assembly: AssemblyCulture("")]
[assembly: ComVisible(false)]
[assembly: Guid("__APP_GUID__")]
[assembly: AssemblyVersion("2.5.0.0")]
[assembly: AssemblyFileVersion("2.5.0.0")]

namespace OfficeCoordinatorDesktop
{
    internal static class Bootstrap
    {
        internal static string RuntimeDir;

        [STAThread]
        private static void Main()
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072; // TLS 1.2

            string baseLocal = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "OfficeCoordinatorAI"
            );
            RuntimeDir = Path.Combine(baseLocal, "wv2_runtime_v25");
            if (!Directory.Exists(RuntimeDir)) Directory.CreateDirectory(RuntimeDir);

            ExtractIfMissing("WV2_CORE", Path.Combine(RuntimeDir, "Microsoft.Web.WebView2.Core.dll"));
            ExtractIfMissing("WV2_WINFORMS", Path.Combine(RuntimeDir, "Microsoft.Web.WebView2.WinForms.dll"));
            string loaderRes = Environment.Is64BitProcess ? "WV2_LOADER_X64" : "WV2_LOADER_X86";
            ExtractIfMissing(loaderRes, Path.Combine(RuntimeDir, "WebView2Loader.dll"));

            AppDomain.CurrentDomain.AssemblyResolve += OnResolveAssembly;

            bool createdNew;
            using (Mutex mutex = new Mutex(true, "Local\\__MUTEX_NAME__", out createdNew))
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                StartApp();
            }
        }

        private static void ExtractIfMissing(string resName, string targetPath)
        {
            try
            {
                if (File.Exists(targetPath) && new FileInfo(targetPath).Length > 1024) return;
                using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(resName))
                {
                    if (s == null) return;
                    using (FileStream fs = new FileStream(targetPath, FileMode.Create, FileAccess.Write, FileShare.Read))
                    {
                        s.CopyTo(fs);
                    }
                }
            }
            catch { }
        }

        private static Assembly OnResolveAssembly(object sender, ResolveEventArgs args)
        {
            try
            {
                string simpleName = new AssemblyName(args.Name).Name + ".dll";
                string candidate = Path.Combine(RuntimeDir, simpleName);
                if (File.Exists(candidate)) return Assembly.LoadFrom(candidate);
            }
            catch { }
            return null;
        }

        [MethodImpl(MethodImplOptions.NoInlining)]
        private static void StartApp()
        {
            AppRunner.Run(RuntimeDir);
        }
    }

    internal static class AppRunner
    {
        public static void Run(string runtimeDir)
        {
            try
            {
                CoreWebView2Environment.SetLoaderDllFolderPath(runtimeDir);
            }
            catch { }
            Application.Run(new MainForm());
        }
    }

    internal sealed class MainForm : Form
    {
        private const string BASE_URL = "__SERVER_URL__";
        private const string APP_ROLE = "__APP_ROLE__";
        private const string DEFAULT_PATH = "__DEFAULT_PATH__";
        private const string WINDOW_TITLE = "__APP_TITLE__";

        [DllImport("dwmapi.dll")]
        private static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);

        private WebView2 webView;
        private NotifyIcon trayIcon;
        private System.Windows.Forms.Timer pollTimer;
        private HashSet<string> seenAlerts = new HashSet<string>();
        private int currentMemberId = 0;
        private string memberIdFile = "";
        private string memoryRootDir = "";
        private string mediaCacheDir = "";
        private string offlineHtmlPath = "";
        private DateTime lastSyncTime = DateTime.MinValue;
        private readonly object saveLock = new object();
        private bool allowRealExit = false;
        private bool trayHintShown = false;

        public MainForm()
        {
            this.Text = WINDOW_TITLE;
            this.Size = new Size(1020, 820);
            this.MinimumSize = new Size(420, 560);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(237, 242, 251);

            InitOfflineMemoryDirs();

            string profileDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "OfficeCoordinatorAI",
                "profile_" + APP_ROLE.ToLowerInvariant()
            );
            if (!Directory.Exists(profileDir)) Directory.CreateDirectory(profileDir);
            memberIdFile = Path.Combine(profileDir, "selected_member_id.txt");
            try
            {
                if (File.Exists(memberIdFile))
                {
                    int parsed;
                    if (int.TryParse(File.ReadAllText(memberIdFile).Trim(), out parsed)) currentMemberId = parsed;
                }
            }
            catch { }

            Icon exeIcon = Icon.ExtractAssociatedIcon(Assembly.GetExecutingAssembly().Location) ?? SystemIcons.Application;
            this.Icon = exeIcon;

            // Enable Windows 11 smooth rounded window corners
            try
            {
                int pref = 2; // DWMWCP_ROUND
                DwmSetWindowAttribute(this.Handle, 33, ref pref, sizeof(int));
            }
            catch { }

            SetupTray(exeIcon);
            SetupWebView();

            pollTimer = new System.Windows.Forms.Timer();
            pollTimer.Interval = 20000;
            pollTimer.Tick += (s, e) => PollCloud();
            pollTimer.Start();
            PollCloud();
        }

        private void SetupTray(Icon exeIcon)
        {
            ContextMenuStrip menu = new ContextMenuStrip();

            ToolStripMenuItem openItem = new ToolStripMenuItem("Open " + WINDOW_TITLE);
            openItem.Font = new Font(menu.Font, FontStyle.Bold);
            openItem.Click += (s, e) => RestoreWindow();
            menu.Items.Add(openItem);

            ToolStripMenuItem memItem = new ToolStripMenuItem("Open Offline Memory Folder (Local PC Backup)");
            memItem.Click += (s, e) => OpenMemoryFolder();
            menu.Items.Add(memItem);

            ToolStripMenuItem reloadItem = new ToolStripMenuItem("Refresh Cloud Data");
            reloadItem.Click += (s, e) =>
            {
                if (webView != null && webView.CoreWebView2 != null) webView.CoreWebView2.Reload();
                PollCloud();
            };
            menu.Items.Add(reloadItem);

            menu.Items.Add(new ToolStripSeparator());

            ToolStripMenuItem exitItem = new ToolStripMenuItem("Exit Completely");
            exitItem.Click += (s, e) =>
            {
                allowRealExit = true;
                trayIcon.Visible = false;
                Application.Exit();
            };
            menu.Items.Add(exitItem);

            trayIcon = new NotifyIcon();
            trayIcon.Icon = exeIcon;
            trayIcon.Text = WINDOW_TITLE.Length > 60 ? WINDOW_TITLE.Substring(0, 60) : WINDOW_TITLE;
            trayIcon.ContextMenuStrip = menu;
            trayIcon.Visible = true;
            trayIcon.DoubleClick += (s, e) => RestoreWindow();
            trayIcon.BalloonTipClicked += (s, e) => RestoreWindow();
        }

        private void RestoreWindow()
        {
            this.Show();
            if (this.WindowState == FormWindowState.Minimized)
                this.WindowState = FormWindowState.Normal;
            this.Activate();
        }

        private async void SetupWebView()
        {
            try
            {
                webView = new WebView2();
                webView.Dock = DockStyle.Fill;
                webView.DefaultBackgroundColor = Color.FromArgb(237, 242, 251);
                this.Controls.Add(webView);

                string userDataDir = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "OfficeCoordinatorAI",
                    "profile_" + APP_ROLE.ToLowerInvariant()
                );

                CoreWebView2Environment env = await CoreWebView2Environment.CreateAsync(null, userDataDir);
                await webView.EnsureCoreWebView2Async(env);

                webView.CoreWebView2.Settings.IsStatusBarEnabled = false;
                webView.CoreWebView2.Settings.AreDefaultContextMenusEnabled = true;
                webView.CoreWebView2.Settings.AreDevToolsEnabled = false;

                // Automatically allow Microphone inside our app for Live Voice Assistant!
                webView.CoreWebView2.PermissionRequested += (s, e) =>
                {
                    if (e.PermissionKind == CoreWebView2PermissionKind.Microphone)
                    {
                        e.State = CoreWebView2PermissionState.Allow;
                    }
                };

                // Receive Employee selected member ID & Local Memory commands
                webView.CoreWebView2.WebMessageReceived += (s, e) =>
                {
                    try
                    {
                        string msg = e.TryGetWebMessageAsString();
                        if (msg == null) return;
                        if (msg.StartsWith("MEMBER:"))
                        {
                            int mid;
                            if (int.TryParse(msg.Substring(7).Trim(), out mid))
                            {
                                currentMemberId = mid;
                                try { File.WriteAllText(memberIdFile, mid.ToString()); } catch { }
                                PollCloud(true);
                            }
                        }
                        else if (msg == "OPEN_MEMORY_FOLDER")
                        {
                            PollCloud(true);
                            OpenMemoryFolder();
                        }
                        else if (msg == "SYNC_NOW")
                        {
                            if ((DateTime.UtcNow - lastSyncTime).TotalSeconds >= 2.5)
                            {
                                PollCloud(true);
                            }
                        }
                    }
                    catch { }
                };

                // If PC has no internet when opened, automatically display Local Offline Memory Viewer!
                webView.CoreWebView2.NavigationCompleted += (s, e) =>
                {
                    try
                    {
                        if (!e.IsSuccess && !string.IsNullOrEmpty(offlineHtmlPath) && File.Exists(offlineHtmlPath))
                        {
                            string cur = webView.CoreWebView2.Source ?? "";
                            if (!cur.StartsWith("file:", StringComparison.OrdinalIgnoreCase))
                            {
                                webView.CoreWebView2.Navigate(new Uri(offlineHtmlPath).AbsoluteUri);
                            }
                        }
                    }
                    catch { }
                };

                // Open external WhatsApp links cleanly in default handler / WhatsApp Desktop
                webView.CoreWebView2.NewWindowRequested += (s, e) =>
                {
                    if (e.Uri != null && !e.Uri.StartsWith(BASE_URL, StringComparison.OrdinalIgnoreCase))
                    {
                        e.Handled = true;
                        try { Process.Start(e.Uri); } catch { }
                    }
                };

                webView.CoreWebView2.Navigate(BASE_URL + DEFAULT_PATH);
            }
            catch
            {
                // Fallback if WebView2 runtime is missing on an older PC
                try { Process.Start(BASE_URL + DEFAULT_PATH); } catch { }
            }
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            if (!allowRealExit && e.CloseReason == CloseReason.UserClosing)
            {
                e.Cancel = true;
                this.Hide();
                if (!trayHintShown)
                {
                    trayHintShown = true;
                    trayIcon.ShowBalloonTip(
                        3500,
                        WINDOW_TITLE,
                        "Running in System Tray for 10 AM - 9 PM live reminders. Right-click tray icon -> Exit to quit.",
                        ToolTipIcon.Info
                    );
                }
                return;
            }
            if (trayIcon != null) trayIcon.Visible = false;
            base.OnFormClosing(e);
        }

        private void ShowAlertBalloon(string title, string msg, bool urgent)
        {
            try
            {
                if (urgent) SystemSounds.Exclamation.Play();
                else SystemSounds.Asterisk.Play();
                trayIcon.ShowBalloonTip(6500, title, msg, urgent ? ToolTipIcon.Warning : ToolTipIcon.Info);
            }
            catch { }
        }

        private void InitOfflineMemoryDirs()
        {
            try
            {
                string candidate = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Office_Offline_Memory", APP_ROLE);
                Directory.CreateDirectory(candidate);
                string probe = Path.Combine(candidate, ".write_test");
                File.WriteAllText(probe, "ok");
                File.Delete(probe);
                memoryRootDir = candidate;
            }
            catch
            {
                try
                {
                    memoryRootDir = Path.Combine(
                        Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
                        "Office_Offline_Memory",
                        APP_ROLE
                    );
                    Directory.CreateDirectory(memoryRootDir);
                }
                catch { }
            }

            if (!string.IsNullOrEmpty(memoryRootDir))
            {
                mediaCacheDir = Path.Combine(memoryRootDir, "Voice_And_Files");
                try { Directory.CreateDirectory(mediaCacheDir); } catch { }
                offlineHtmlPath = Path.Combine(memoryRootDir, "1_Offline_Memory_Viewer.html");
            }
        }

        private void OpenMemoryFolder()
        {
            try
            {
                if (!string.IsNullOrEmpty(memoryRootDir) && Directory.Exists(memoryRootDir))
                {
                    Process.Start("explorer.exe", memoryRootDir);
                }
            }
            catch { }
        }

        private static string SafeStr(Dictionary<string, object> d, string key)
        {
            if (d == null || !d.ContainsKey(key) || d[key] == null) return "";
            return Convert.ToString(d[key]);
        }

        private static string HtmlEsc(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            return s.Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;").Replace("\"", "&quot;");
        }

        private static string CsvEsc(string s)
        {
            if (s == null) return "\"\"";
            return "\"" + s.Replace("\"", "\"\"").Replace("\r", " ").Replace("\n", " ") + "\"";
        }

        private static string SanitizeFileName(string name)
        {
            if (string.IsNullOrEmpty(name)) return "attachment.bin";
            foreach (char c in Path.GetInvalidFileNameChars()) name = name.Replace(c, '_');
            return name;
        }

        private string CacheMediaOffline(WebClient wc, string mediaId, string preferredName)
        {
            if (string.IsNullOrEmpty(mediaId) || string.IsNullOrEmpty(mediaCacheDir)) return "";
            try
            {
                string safeName = SanitizeFileName(preferredName);
                string relFile = mediaId + "_" + safeName;
                string fullPath = Path.Combine(mediaCacheDir, relFile);
                if (!File.Exists(fullPath) || new FileInfo(fullPath).Length == 0)
                {
                    wc.DownloadFile(BASE_URL + "/api/media/" + mediaId, fullPath);
                }
                return "Voice_And_Files/" + relFile;
            }
            catch
            {
                return "";
            }
        }

        private void SaveOfflineMemorySnapshot(string rawJson, Dictionary<string, object> data, WebClient wc)
        {
            if (string.IsNullOrEmpty(memoryRootDir) || data == null) return;
            lock (saveLock)
            {
                try
                {
                    // 1. Raw Complete JSON Database Backup
                    File.WriteAllText(Path.Combine(memoryRootDir, "4_Full_Database_Backup.json"), rawJson, Encoding.UTF8);

                    ArrayList tasks = data.ContainsKey("tasks") ? (data["tasks"] as ArrayList) : null;
                    ArrayList queries = data.ContainsKey("queries") ? (data["queries"] as ArrayList) : null;
                    ArrayList convs = data.ContainsKey("conversations") ? (data["conversations"] as ArrayList) : null;

                    StringBuilder csv = new StringBuilder();
                    csv.AppendLine("Task_ID,Status,Employee,Assigned_By,Task_Title,Deadline,Boss_Spoken_Transcript,Latest_Employee_Update");

                    StringBuilder journal = new StringBuilder();
                    journal.AppendLine("====================================================================");
                    journal.AppendLine("  OFFICE COORDINATOR AI — LOCAL OFFLINE MEMORY (" + APP_ROLE + ")");
                    journal.AppendLine("  Last Synced: " + DateTime.Now.ToString("dd-MMM-yyyy hh:mm:ss tt"));
                    journal.AppendLine("====================================================================");
                    journal.AppendLine();

                    StringBuilder html = new StringBuilder();
                    html.AppendLine("<!DOCTYPE html><html><head><meta charset='UTF-8'><title>Offline Office Memory - " + HtmlEsc(APP_ROLE) + "</title>");
                    html.AppendLine("<style>body{font-family:'Segoe UI',system-ui,sans-serif;background:#eef3fb;color:#0f172a;max-width:860px;margin:24px auto;padding:0 16px;}");
                    html.AppendLine(".card{background:#fff;border-radius:18px;padding:16px 20px;margin-bottom:12px;box-shadow:0 6px 20px rgba(15,23,42,0.06);}");
                    html.AppendLine("h1{font-size:22px;margin-bottom:4px;} h2{font-size:17px;margin:22px 0 10px;color:#334155;}");
                    html.AppendLine(".tag{display:inline-block;padding:3px 10px;border-radius:99px;font-size:12px;font-weight:700;background:#e0e7ff;color:#4338ca;}");
                    html.AppendLine("audio{height:34px;margin-top:8px;max-width:100%;}</style></head><body>");
                    html.AppendLine("<div class='card'><h1>💾 Local Offline Office Memory (" + HtmlEsc(APP_ROLE) + ")</h1>");
                    html.AppendLine("<div style='font-size:13px;color:#64748b;'>Saved automatically on this PC • Last Updated: " + HtmlEsc(DateTime.Now.ToString("dd MMM yyyy, hh:mm:ss tt")) + "</div></div>");

                    // 2. Tasks + Download Voice Recordings & Attached Files Offline
                    journal.AppendLine("--- [1] TASKS MEMORY ---");
                    html.AppendLine("<h2>📋 Tasks Memory</h2>");
                    if (tasks != null && tasks.Count > 0)
                    {
                        foreach (object tObj in tasks)
                        {
                            Dictionary<string, object> t = tObj as Dictionary<string, object>;
                            if (t == null) continue;
                            string id = SafeStr(t, "id");
                            string st = SafeStr(t, "status");
                            string emp = SafeStr(t, "member_name");
                            string by = SafeStr(t, "assigned_by");
                            string title = SafeStr(t, "title");
                            string dl = SafeStr(t, "deadline_friendly");
                            string bTrans = SafeStr(t, "boss_transcript");
                            string etaNote = SafeStr(t, "eta_note");

                            string bVoiceRel = CacheMediaOffline(wc, SafeStr(t, "boss_voice_id"), "Task" + id + "_Boss_Voice.webm");
                            string eVoiceRel = CacheMediaOffline(wc, SafeStr(t, "emp_voice_id"), "Task" + id + "_" + emp + "_Voice.webm");
                            string bFileRel = CacheMediaOffline(wc, SafeStr(t, "boss_file_id"), "Task" + id + "_" + (SafeStr(t, "boss_file_name").Length > 0 ? SafeStr(t, "boss_file_name") : "file.bin"));
                            string eFileRel = CacheMediaOffline(wc, SafeStr(t, "emp_file_id"), "Task" + id + "_Edited_" + (SafeStr(t, "emp_file_name").Length > 0 ? SafeStr(t, "emp_file_name") : "file.bin"));

                            csv.AppendLine(string.Join(",", new string[] {
                                CsvEsc(id), CsvEsc(st), CsvEsc(emp), CsvEsc(by), CsvEsc(title), CsvEsc(dl), CsvEsc(bTrans), CsvEsc(etaNote)
                            }));

                            journal.AppendLine("[#" + id + "] " + emp + " (" + st.ToUpperInvariant() + ") | By: " + by + " | Deadline: " + dl);
                            journal.AppendLine("   Kaam: " + title);
                            if (bTrans.Length > 0) journal.AppendLine("   Spoken Instruction: \"" + bTrans + "\"");
                            if (etaNote.Length > 0) journal.AppendLine("   Latest Update: " + etaNote);
                            journal.AppendLine();

                            html.AppendLine("<div class='card'><div style='display:flex;justify-content:space-between;'><strong>👤 " + HtmlEsc(emp) + " — " + HtmlEsc(title) + "</strong><span class='tag'>" + HtmlEsc(st.ToUpperInvariant()) + " • " + HtmlEsc(dl) + "</span></div>");
                            if (bTrans.Length > 0) html.AppendLine("<div style='margin-top:6px;font-size:13.5px;color:#334155;'>🗣️ <em>\"" + HtmlEsc(bTrans) + "\"</em> (" + HtmlEsc(by) + ")</div>");
                            html.AppendLine("<div style='margin-top:6px;font-size:13px;color:#475569;'>💬 Update: " + HtmlEsc(etaNote) + "</div>");
                            if (bVoiceRel.Length > 0) html.AppendLine("<div><small>Boss Voice:</small><br><audio controls src='" + HtmlEsc(bVoiceRel) + "'></audio></div>");
                            if (eVoiceRel.Length > 0) html.AppendLine("<div><small>Employee Voice:</small><br><audio controls src='" + HtmlEsc(eVoiceRel) + "'></audio></div>");
                            if (bFileRel.Length > 0) html.AppendLine("<div style='margin-top:6px;'><a href='" + HtmlEsc(bFileRel) + "' target='_blank'>📎 Open Attached File</a></div>");
                            if (eFileRel.Length > 0) html.AppendLine("<div style='margin-top:6px;'><a href='" + HtmlEsc(eFileRel) + "' target='_blank'>📥 Open Employee Reply File</a></div>");
                            html.AppendLine("</div>");
                        }
                    }
                    else
                    {
                        journal.AppendLine("No tasks recorded yet.\r\n");
                        html.AppendLine("<div class='card'>No tasks yet.</div>");
                    }

                    // 3. Separate Queries / Doubts Memory
                    journal.AppendLine("--- [2] QUERIES & DOUBTS (SEPARATE FROM TASKS) ---");
                    html.AppendLine("<h2>💬 Separate Queries & Doubts</h2>");
                    if (queries != null && queries.Count > 0)
                    {
                        foreach (object qObj in queries)
                        {
                            Dictionary<string, object> q = qObj as Dictionary<string, object>;
                            if (q == null) continue;
                            string qid = SafeStr(q, "id");
                            string fl = SafeStr(q, "from_label");
                            string tl = SafeStr(q, "to_label");
                            string qt = SafeStr(q, "question_text");
                            string rt = SafeStr(q, "reply_text");
                            string rb = SafeStr(q, "reply_by");
                            string tm = SafeStr(q, "created_friendly");

                            string qvRel = CacheMediaOffline(wc, SafeStr(q, "question_voice_id"), "Query" + qid + "_Ask_Voice.webm");
                            string rvRel = CacheMediaOffline(wc, SafeStr(q, "reply_voice_id"), "Query" + qid + "_Reply_Voice.webm");

                            journal.AppendLine("[Query #" + qid + "] " + fl + " -> " + tl + " (" + tm + ")");
                            journal.AppendLine("   Sawal: " + qt);
                            if (rt.Length > 0) journal.AppendLine("   Jawab (" + rb + "): " + rt);
                            journal.AppendLine();

                            html.AppendLine("<div class='card'><strong>💬 " + HtmlEsc(fl) + " → " + HtmlEsc(tl) + "</strong> <span style='font-size:12px;color:#64748b;'>(" + HtmlEsc(tm) + ")</span>");
                            html.AppendLine("<div style='margin-top:6px;'>❓ " + HtmlEsc(qt) + "</div>");
                            if (qvRel.Length > 0) html.AppendLine("<div><audio controls src='" + HtmlEsc(qvRel) + "'></audio></div>");
                            if (rt.Length > 0) html.AppendLine("<div style='margin-top:8px;padding:8px 12px;background:#dcfce7;border-radius:10px;'>✅ <strong>" + HtmlEsc(rb) + ":</strong> " + HtmlEsc(rt) + "</div>");
                            if (rvRel.Length > 0) html.AppendLine("<div><audio controls src='" + HtmlEsc(rvRel) + "'></audio></div>");
                            html.AppendLine("</div>");
                        }
                    }
                    else
                    {
                        journal.AppendLine("No separate queries yet.\r\n");
                        html.AppendLine("<div class='card'>No queries yet.</div>");
                    }

                    // 4. Chronological Conversation Memory
                    journal.AppendLine("--- [3] FULL CONVERSATION & VOICE COMMAND LOG ---");
                    html.AppendLine("<h2>🎙️ Conversation & Voice Log</h2>");
                    if (convs != null && convs.Count > 0)
                    {
                        foreach (object cObj in convs)
                        {
                            Dictionary<string, object> c = cObj as Dictionary<string, object>;
                            if (c == null) continue;
                            string actor = SafeStr(c, "actor");
                            string kind = SafeStr(c, "kind");
                            string ut = SafeStr(c, "user_text");
                            string at = SafeStr(c, "assistant_text");
                            string tf = SafeStr(c, "time_friendly");

                            journal.AppendLine("[" + tf + "] " + actor + " (" + kind + "): " + ut);
                            if (at.Length > 0) journal.AppendLine("   -> " + at);

                            html.AppendLine("<div class='card' style='padding:12px 16px;'><div style='font-size:12px;color:#64748b;'>" + HtmlEsc(tf) + " • <strong>" + HtmlEsc(actor) + "</strong> (" + HtmlEsc(kind) + ")</div>");
                            html.AppendLine("<div style='margin-top:4px;'>🗣️ " + HtmlEsc(ut) + "</div>");
                            if (at.Length > 0) html.AppendLine("<div style='margin-top:4px;font-size:13px;color:#4f46e5;'>🤖 " + HtmlEsc(at) + "</div>");
                            html.AppendLine("</div>");
                        }
                    }
                    else
                    {
                        journal.AppendLine("No conversations logged yet.\r\n");
                        html.AppendLine("<div class='card'>No conversations logged yet.</div>");
                    }

                    html.AppendLine("</body></html>");

                    File.WriteAllText(Path.Combine(memoryRootDir, "2_Tasks_Memory.csv"), "\uFEFF" + csv.ToString(), Encoding.UTF8);
                    File.WriteAllText(Path.Combine(memoryRootDir, "3_Conversations_And_Queries.txt"), journal.ToString(), Encoding.UTF8);
                    File.WriteAllText(offlineHtmlPath, html.ToString(), Encoding.UTF8);
                }
                catch { }
            }
        }

        private void PollCloud(bool forceSave = false)
        {
            lastSyncTime = DateTime.UtcNow;
            ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    using (WebClient wc = new WebClient())
                    {
                        wc.Encoding = Encoding.UTF8;
                        wc.Headers.Add("Cache-Control", "no-cache");
                        string url = BASE_URL + "/api/bootstrap?role=" + APP_ROLE;
                        if (APP_ROLE == "EMPLOYEE" && currentMemberId > 0)
                        {
                            url += "&member_id=" + currentMemberId.ToString();
                        }
                        string json = wc.DownloadString(url);
                        JavaScriptSerializer ser = new JavaScriptSerializer();
                        Dictionary<string, object> data = ser.Deserialize<Dictionary<string, object>>(json);

                        // Automatically save Conversations, Tasks, Queries & Voice Recordings to Local Offline PC Folder!
                        SaveOfflineMemorySnapshot(json, data, wc);

                        if (!this.IsDisposed && this.IsHandleCreated)
                        {
                            this.BeginInvoke((MethodInvoker)delegate { ProcessCloudData(data); });
                        }
                    }
                }
                catch { }
            });
        }

        private void ProcessCloudData(Dictionary<string, object> data)
        {
            if (data == null) return;

            // STRICT ZERO-SPAM RULE: Only notify on targeted alerts meant specifically for THIS role / employee,
            // and ONLY pop a Windows Tray balloon if the window is minimized or hidden in tray!
            if (data.ContainsKey("my_alerts"))
            {
                ArrayList alerts = data["my_alerts"] as ArrayList;
                if (alerts != null)
                {
                    foreach (object aObj in alerts)
                    {
                        Dictionary<string, object> al = aObj as Dictionary<string, object>;
                        if (al == null) continue;
                        string aid = Convert.ToString(al["alert_id"]);
                        if (seenAlerts.Contains(aid)) continue;
                        seenAlerts.Add(aid);

                        bool windowHiddenOrMin = !this.Visible || this.WindowState == FormWindowState.Minimized;
                        if (windowHiddenOrMin)
                        {
                            string headline = al.ContainsKey("headline") ? Convert.ToString(al["headline"]) : "Live Office Assistant";
                            string spoken = al.ContainsKey("spoken_text") ? Convert.ToString(al["spoken_text"]) : "Tap to open";
                            string kind = al.ContainsKey("kind") ? Convert.ToString(al["kind"]) : "";
                            ShowAlertBalloon(headline, spoken, kind == "boss_ask_permission" || kind == "boss_ping");
                        }
                    }
                }
            }
        }
    }
}
"""


def ensure_webview2_sdk():
    core_dll = SDK_PKG / "lib" / "net462" / "Microsoft.Web.WebView2.Core.dll"
    if core_dll.exists():
        return
    SDK_PKG.mkdir(parents=True, exist_ok=True)
    nupkg = BUILD_TMP / "webview2.nupkg"
    print("Downloading official Microsoft.Web.WebView2 NuGet SDK...")
    urllib.request.urlretrieve("https://www.nuget.org/api/v2/package/Microsoft.Web.WebView2/1.0.2903.40", nupkg)
    with zipfile.ZipFile(nupkg, "r") as zf:
        zf.extractall(SDK_PKG)


def main():
    ensure_webview2_sdk()
    apps = [
        {
            "role": "MAKER",
            "exe": "1_OfficeCoordinator_Maker.exe",
            "zip": "1_Maker_Software.zip",
            "title": "Office Coordinator AI — Maker Studio",
            "desc": "Maker Control Center for AI Office Coordinator (10 AM - 9 PM)",
            "path": "/",
            "guid": "71f42a91-4c9e-4c13-9d0a-11b7e5f00101",
            "mutex": "OfficeCoord_Maker_WV2",
            "c1": (79, 70, 229),    # Royal Indigo
            "c2": (6, 182, 212),    # Liquid Cyan
            "c3": (236, 72, 153),   # Aurora Rose
            "badge": "AI",
        },
        {
            "role": "BOSS1",
            "exe": "2_OfficeCoordinator_Boss1.exe",
            "zip": "2_Boss1_Software.zip",
            "title": "Office Coordinator AI — Boss 1 Live Dashboard",
            "desc": "Executive Live Status & Human Voice Briefing for Boss 1",
            "path": "/boss1",
            "guid": "71f42a91-4c9e-4c13-9d0a-11b7e5f00102",
            "mutex": "OfficeCoord_Boss1_WV2",
            "c1": (30, 27, 75),     # Obsidian Navy
            "c2": (79, 70, 229),    # Sapphire
            "c3": (245, 158, 11),   # Executive Gold
            "badge": "B1",
        },
        {
            "role": "BOSS2",
            "exe": "3_OfficeCoordinator_Boss2.exe",
            "zip": "3_Boss2_Software.zip",
            "title": "Office Coordinator AI — Boss 2 Live Dashboard",
            "desc": "Executive Live Status & Human Voice Briefing for Boss 2",
            "path": "/boss2",
            "guid": "71f42a91-4c9e-4c13-9d0a-11b7e5f00103",
            "mutex": "OfficeCoord_Boss2_WV2",
            "c1": (15, 23, 42),     # Midnight Slate
            "c2": (14, 165, 233),   # Ocean Blue
            "c3": (16, 185, 129),   # Executive Emerald
            "badge": "B2",
        },
        {
            "role": "EMPLOYEE",
            "exe": "4_OfficeCoordinator_Employee.exe",
            "zip": "4_Employee_Software.zip",
            "title": "Office Coordinator AI — Employee Work App",
            "desc": "1-Tap Task Status & Voice Reminders for Office Employees",
            "path": "/team",
            "guid": "71f42a91-4c9e-4c13-9d0a-11b7e5f00104",
            "mutex": "OfficeCoord_Employee_WV2",
            "c1": (13, 148, 136),   # Vibrant Teal
            "c2": (59, 130, 246),   # Sky Blue
            "c3": (52, 211, 153),   # Mint Glow
            "badge": "TM",
        },
    ]

    manifest_path = BUILD_TMP / "app.manifest"
    manifest_path.write_text(APP_MANIFEST, encoding="utf-8")

    wv2_core = SDK_PKG / "lib" / "net462" / "Microsoft.Web.WebView2.Core.dll"
    wv2_wf = SDK_PKG / "lib" / "net462" / "Microsoft.Web.WebView2.WinForms.dll"
    wv2_x64 = SDK_PKG / "runtimes" / "win-x64" / "native" / "WebView2Loader.dll"
    wv2_x86 = SDK_PKG / "runtimes" / "win-x86" / "native" / "WebView2Loader.dll"

    csc = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    previews = []

    for app in apps:
        ico_path = BUILD_TMP / f"{app['role']}.ico"
        img256 = create_liquid_glass_logo(app["c1"], app["c2"], app["c3"], app["badge"], ico_path)
        previews.append((app["exe"], img256))

        cs_code = (
            CS_TEMPLATE
            .replace("__APP_TITLE__", app["title"])
            .replace("__APP_DESC__", app["desc"])
            .replace("__APP_GUID__", app["guid"])
            .replace("__MUTEX_NAME__", app["mutex"])
            .replace("__APP_ROLE__", app["role"])
            .replace("__DEFAULT_PATH__", app["path"]).replace("__SERVER_URL__", SERVER_URL)
        )
        cs_file = BUILD_TMP / f"{app['role']}.cs"
        cs_file.write_text(cs_code, encoding="utf-8")

        out_exe = OUT_DIR / app["exe"]
        cmd = [
            csc,
            "/nologo",
            "/target:winexe",
            "/optimize+",
            f"/win32icon:{ico_path}",
            f"/win32manifest:{manifest_path}",
            f"/out:{out_exe}",
            f"/r:{wv2_core}",
            f"/r:{wv2_wf}",
            "/r:System.dll",
            "/r:System.Drawing.dll",
            "/r:System.Windows.Forms.dll",
            "/r:System.Web.Extensions.dll",
            f"/resource:{wv2_core},WV2_CORE",
            f"/resource:{wv2_wf},WV2_WINFORMS",
            f"/resource:{wv2_x64},WV2_LOADER_X64",
            f"/resource:{wv2_x86},WV2_LOADER_X86",
            str(cs_file),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Compile failed for {app['exe']}:\n{res.stdout}\n{res.stderr}")

        size_kb = out_exe.stat().st_size / 1024.0
        print(f"Built {app['exe']} ({size_kb:.1f} KB)")

        with zipfile.ZipFile(ZIP_DIR / app["zip"], "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(out_exe, app["exe"])

    # Compose a crisp visual QA preview sheet of the 4 app logos
    sheet = Image.new("RGBA", (256 * 4 + 100, 320), (241, 245, 249, 255))
    sd = ImageDraw.Draw(sheet)
    try:
        lf = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18)
    except Exception:
        lf = ImageFont.load_default()
    for idx, (ename, im) in enumerate(previews):
        x0 = 20 + idx * (256 + 20)
        sheet.alpha_composite(im, (x0, 16))
        short_lbl = ename.replace("_OfficeCoordinator_", " — ").replace(".exe", "")
        sd.text((x0 + 28, 282), short_lbl, font=lf, fill=(15, 23, 42, 255))
    preview_path = BUILD_TMP / "logos_preview.png"
    sheet.save(preview_path)
    print(f"Saved logo preview sheet: {preview_path}")


if __name__ == "__main__":
    main()
