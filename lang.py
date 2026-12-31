# Choosing a language in the settings and restarting, as a user does.
import subprocess, sys, time
from marionette_driver.marionette import Marionette
exe, profile = sys.argv[1:3]
subprocess.Popen([exe, "--marionette", "--remote-allow-system-access", "--profile", profile, "about:dsnakes"])
def connect():
    last = None
    for _ in range(40):
        try:
            m = Marionette(host="127.0.0.1", port=2828); m.start_session(); m.set_context("chrome"); return m
        except Exception as e:
            last = e
            time.sleep(1)
    raise SystemExit(f"no answer: {last!r}")
m = connect()
print("      now:", m.execute_script("return Services.locale.appLocaleAsBCP47"), flush=True)
m.execute_async_script("""let done = arguments[0]; (async () => {
  let d; for (let i = 0; i < 40 && !d; i++) { let t = gBrowser.tabs.find(t => t.linkedBrowser.currentURI.spec == "about:dsnakes"); d = t?.linkedBrowser.contentDocument?.querySelector("#language option:nth-child(7)")?.ownerDocument; await new Promise(r => setTimeout(r, 500)); }
  let s = d.getElementById("language"); s.value = "fr"; s.dispatchEvent(new d.defaultView.Event("change"));
  await new Promise(r => setTimeout(r, 1500));
  Services.env.set("MOZ_MARIONETTE", "1");
  let b = d.getElementById("relaunchnow");
  done(b.tagName + " " + b.hidden); setTimeout(() => b.click(), 300);
})()""", script_timeout=60000)
time.sleep(12)
m = connect()
got = m.execute_script("return [Services.locale.appLocaleAsBCP47, document.title].join(' | ')")
print("      after the restart:", got, flush=True)
sys.exit(0 if got.startswith("fr") else 1)
