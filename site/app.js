"use strict";

const platforms = {
  windows: { name: "Windows", installer: "-windows-x64-setup.exe" },
  macos: { name: "macOS", installer: "-macos-universal.dmg" },
  linux: { name: "Linux" },
  android: { name: "Android", installer: "-android.apk" },
};

function detectPlatform(browser) {
  const ua = browser.userAgent || "";
  const platform = browser.userAgentData?.platform || browser.platform || "";
  const device = platform + " " + ua;
  if (/android/i.test(device)) return "android";
  // iPadOS can send the same platform and user-agent strings as a desktop Mac.
  if (/iPad|iPhone|iPod|CrOS/i.test(device) || (/Mac/i.test(platform) && browser.maxTouchPoints > 1)) return null;
  if (/Windows|Win32|Win64/i.test(device)) return "windows";
  if (/Mac/i.test(device)) return "macos";
  if (/Linux/i.test(device)) return "linux";
  return null;
}

function selectDownload(platform) {
  if (Object.prototype.hasOwnProperty.call(platforms, platform)) document.getElementById(platform).open = true;
}

function enableDownloads() {
  const platform = detectPlatform(navigator);
  const recommended = platform && platforms[platform];
  const hero = document.querySelector("#hero-download");
  if (recommended) {
    hero.href = "#" + platform;
  }
  function openFragment() {
    selectDownload(location.hash.slice(1));
  }
  selectDownload(platform);
  openFragment();
  window.addEventListener("hashchange", openFragment);
  for (const link of document.querySelectorAll(".platform-links a, #hero-download")) {
    link.addEventListener("click", () => selectDownload(link.hash.slice(1)));
  }
  const status = document.querySelector("#release-note");
  let releaseVersion = "";
  function updateLabels() {
    const t = window.mirzaTranslate;
    hero.querySelector("span").textContent = recommended
      ? t?.("getFor", { platform: recommended.name }) || "Get Mirza for " + recommended.name
      : t?.("get") || "Get Mirza";
    status.textContent = releaseVersion
      ? t?.("latestVersion", { version: releaseVersion }) || "Latest release " + releaseVersion
      : t?.("fallback") || "If a link opens GitHub, choose the matching file under Assets.";
  }
  updateLabels();
  resolvePackages(hero, recommended).then(version => {
    releaseVersion = version;
    updateLabels();
  });
}

async function resolvePackages(hero, recommended) {
  const releasePage = "https://github.com/erfnemati/mirza/releases/";
  try {
    const response = await fetch("https://api.github.com/repos/erfnemati/mirza/releases/latest", { credentials: "omit" });
    if (!response.ok) throw new Error("Release unavailable");
    const release = await response.json();
    const assets = release.assets.filter(asset =>
      typeof asset.name === "string" && typeof asset.browser_download_url === "string" &&
      asset.browser_download_url.startsWith(releasePage + "download/"));
    let missing = false;
    for (const link of document.querySelectorAll("[data-asset]")) {
      const suffix = link.dataset.asset;
      const asset = assets.find(file => file.name.endsWith(suffix));
      if (!asset) {
        missing = true;
        continue;
      }
      link.href = asset.browser_download_url;
      if (recommended?.installer === suffix) hero.href = link.href;
    }
    return missing || typeof release.tag_name !== "string" ? "" : release.tag_name;
  } catch {
    return "";
  }
}

enableDownloads();
