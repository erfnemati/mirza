"use strict";

(() => {
  const strings = JSON.parse(document.querySelector("#locale-strings")?.textContent || "{}");
  window.mirzaTranslate = (key, values = {}) => strings[key]?.replace(/\{(\w+)\}/g, (_, name) => values[name] || "");

  // Keep the old shared preview links working. The language menu only uses paths.
  const legacy = new URL(location.href).searchParams.get("lang");
  const options = [...document.querySelectorAll(".locale-options a")];
  const oldTarget = options.find(link => link.dataset.locale === legacy);
  if (legacy && oldTarget) {
    const url = new URL(oldTarget.href);
    url.hash = location.hash;
    location.replace(url);
    return;
  }
  const menu = document.querySelector(".locale-switch");
  menu?.addEventListener("keydown", event => {
    if (event.key === "Escape" && menu.open) {
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });
  document.addEventListener("click", event => {
    if (menu?.open && !menu.contains(event.target)) menu.open = false;
  });
  for (const option of options) {
    option.addEventListener("click", () => { option.hash = location.hash; });
  }
})();
