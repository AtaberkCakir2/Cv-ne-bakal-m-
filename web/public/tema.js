// Kayıtlı temayı ilk çizimden önce uygula (yanıp sönmesin). Anahtar: src/ui/theme.ts
// Ayrı dosyada: satır içi betik olsaydı sıkı CSP (script-src 'self') onu engellerdi (go-live #12).
(function () {
  try {
    var t = localStorage.getItem("careerai-theme");
    if (t === "light" || t === "dark") document.documentElement.setAttribute("data-theme", t);
  } catch (e) {}
})();
