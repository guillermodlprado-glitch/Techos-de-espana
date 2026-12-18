/* Pantalla de contraseña. Se carga en <head> antes que nada.
   Solo guarda el hash SHA-256 de la contraseña. Para cambiarla:
   python3 -c "import hashlib;print(hashlib.sha256(b'NUEVA').hexdigest())"
   Ojo: es un candado en el navegador; los ficheros del repositorio siguen siendo públicos. */
(function () {
  var HASH = "42ff657a160ee9da4490e9677e969bb03c5429b400d538ed40eb3ab0f22ca6d3";
  var KEY = "techos-acceso";
  try { if (localStorage.getItem(KEY) === HASH) return; } catch (e) {}
  var root = document.documentElement;
  root.classList.add("bloqueada");
  var css = document.createElement("style");
  css.textContent =
    "html.bloqueada body{overflow:hidden}" +
    "#candado{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:24px;background:var(--bg,#f4f0e8);color:var(--ink,#1d1c1a);font-family:Jost,system-ui,sans-serif}" +
    "#candado form{width:min(360px,100%);text-align:center}" +
    "#candado svg{width:84px;height:46px;fill:none;stroke:currentColor;stroke-width:1.4;stroke-linejoin:round}" +
    "#candado h1{font-weight:400;font-size:22px;letter-spacing:.18em;text-transform:uppercase;margin:14px 0 6px}" +
    "#candado p{color:var(--mute,#77726a);margin:0 0 22px;font-size:15px}" +
    "#candado input{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:12px 14px;border:1px solid currentColor;border-radius:0;background:transparent;color:inherit;text-align:center;letter-spacing:.08em}" +
    "#candado button{margin-top:12px;width:100%;font:inherit;font-size:13px;letter-spacing:.2em;text-transform:uppercase;padding:12px;border:1px solid currentColor;background:var(--ink,#1d1c1a);color:var(--bg,#f4f0e8);cursor:pointer}" +
    "#candado .err{color:var(--acc,#8a2a30);min-height:1.6em;margin:10px 0 0;font-size:14px}";
  document.head.appendChild(css);

  async function sha256(t) {
    var b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t));
    return Array.from(new Uint8Array(b)).map(function (x) { return x.toString(16).padStart(2, "0"); }).join("");
  }

  document.addEventListener("DOMContentLoaded", function () {
    var d = document.createElement("div");
    d.id = "candado";
    d.innerHTML =
      '<form autocomplete="off">' +
      '<svg viewBox="0 0 40 22" aria-hidden="true"><path d="M1 21 10 8l4 5 8-12 7 10 3-3 7 13"/></svg>' +
      "<h1>Techos de España</h1>" +
      "<p>Escribe la contraseña para entrar</p>" +
      '<input type="password" aria-label="Contraseña" autofocus>' +
      '<button type="submit">Entrar</button>' +
      '<div class="err" role="alert"></div></form>';
    document.body.appendChild(d);
    var f = d.querySelector("form"), i = d.querySelector("input"), err = d.querySelector(".err");
    f.addEventListener("submit", async function (ev) {
      ev.preventDefault();
      if ((await sha256(i.value.trim())) === HASH) {
        try { localStorage.setItem(KEY, HASH); } catch (e) {}
        root.classList.remove("bloqueada");
        d.remove();
        window.dispatchEvent(new Event("resize"));
      } else {
        err.textContent = "Contraseña incorrecta";
        i.select();
      }
    });
  });
})();
