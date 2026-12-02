import { execSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import manifest from "../public/manifest.json";
import { EVENTS_HOST, EVENTS_SCOPE } from "./calendar/events";
import { FREEBUSY_SCOPE, FREEBUSY_URL } from "./calendar/freebusy";
import pkg from "../package.json";
import bundledCpts from "../../priors/tables/cpts-v3.json";
import parkedCpts from "../../priors/tables/cpts.json";

/** The fixed extension ID from the manifest "key"; changing the key breaks Google Calendar Connect. */
const EXTENSION_ID = "cfinhkcojoecemeekoblphkdolbkicmi";
/** The Google OAuth client (type Chrome Extension, item ID EXTENSION_ID) that Connect signs in with. */
const OAUTH_CLIENT_ID = "143799272972-res3op40bu3dbanb84e5k4aog12ohtkl.apps.googleusercontent.com";

describe("criterion 1: extension is Vite + TS + React, MV3, host permission only canvas.ubc.ca", () => {
  it("is Manifest V3", () => expect(manifest.manifest_version).toBe(3));

  it("host_permissions is exactly canvas.ubc.ca and the Google freeBusy endpoint, with no wildcard hosts or <all_urls>", () => {
    expect(manifest.host_permissions).toEqual(["https://canvas.ubc.ca/*", FREEBUSY_URL, EVENTS_HOST]);
    expect(JSON.stringify(manifest)).not.toContain("<all_urls>");
    expect(manifest).not.toHaveProperty("optional_host_permissions");
    expect(manifest).not.toHaveProperty("content_scripts");
  });

  it("requests only the idle and identity API permissions, plus alarms for the nightly re-plan (issue 205)", () => {
    expect(manifest.permissions).toEqual(["idle", "identity", "alarms"]);
  });

  it("issue 205: the only background entry is the module service worker background.js, and the build emits it at the dist root", () => {
    expect(manifest.background).toEqual({ service_worker: "background.js", type: "module" });
    execSync("npx vite build", { stdio: "pipe" });
    expect(existsSync("dist/background.js")).toBe(true);
    const worker = readFileSync("dist/background.js", "utf8");
    expect(worker).toContain("onAlarm");
    // A service worker has no DOM.
    expect(worker).not.toMatch(/\bdocument\.|\bwindow\./);
  }, 120_000);

  it("issues 61 and 195: oauth2 block asks only for the calendar.freebusy and calendar.events scopes", () => {
    expect(manifest.oauth2.scopes).toEqual([FREEBUSY_SCOPE, EVENTS_SCOPE]);
  });

  it("the manifest key fixes the extension ID, which the Google OAuth client (Chrome Extension type) is registered to", () => {
    // Chrome's ID: the first 32 hex digits of SHA-256(public key DER), each mapped 0-f to a-p.
    const hex = createHash("sha256").update(Buffer.from(manifest.key, "base64")).digest("hex").slice(0, 32);
    const id = [...hex].map((c) => String.fromCharCode(97 + parseInt(c, 16))).join("");
    expect(id).toBe(EXTENSION_ID);
  });

  it("oauth2.client_id is the real Chrome Extension client registered to that ID, not the placeholder", () => {
    expect(manifest.oauth2.client_id).toBe(OAUTH_CLIENT_ID);
    expect(manifest.oauth2.client_id).not.toContain("REPLACE_WITH");
  });

  it("build puts manifest.json and popup.html at the dist root", () => {
    execSync("npx vite build", { stdio: "pipe" });
    expect(existsSync("dist/manifest.json")).toBe(true);
    expect(existsSync("dist/popup.html")).toBe(true);
    expect(readdirSync("dist/assets").length).toBeGreaterThan(0);
  }, 120_000);
});

describe("issue 60: MVP package", () => {
  it("manifest version and package.json version are both 0.2.0", () => {
    expect(manifest.version).toBe("0.2.0");
    expect(pkg.version).toBe("0.2.0");
    expect(manifest.version).toBe(pkg.version);
  });

  it("the built dist bundles the v3 tables (cpts-v3.json) and no longer the parked v2 cpts.json (issue 216)", () => {
    execSync("npx vite build", { stdio: "pipe" });
    const js = readdirSync("dist/assets")
      .filter((f) => f.endsWith(".js"))
      .map((f) => readFileSync(`dist/assets/${f}`, "utf8"))
      .join("\n");
    // Minified JSON keeps its keys, so the model version string appears in the bundle.
    expect(js).toContain(JSON.stringify(bundledCpts.model_version));
    expect(js).toContain(bundledCpts.built_at);
    expect(js).not.toContain(parkedCpts.built_at); // the v2 file is off the active path
  }, 120_000);

  it("permissions are exactly [idle, identity, alarms] and hosts exactly canvas.ubc.ca, Google freeBusy and the Google events endpoint", () => {
    expect(manifest.permissions).toEqual(["idle", "identity", "alarms"]);
    expect(manifest.host_permissions).toEqual(["https://canvas.ubc.ca/*", FREEBUSY_URL, EVENTS_HOST]);
  });
});
