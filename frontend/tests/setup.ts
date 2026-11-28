import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

beforeEach(() => {
  // jsdom does not implement scrolling.
  window.scrollTo = () => {};
  // Each test starts as a new browser tab.
  window.sessionStorage.clear();
  // Tests must never reach a real server, such as one running on this machine.
  vi.stubGlobal("fetch", () => Promise.reject(new TypeError("network is off in tests")));
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  window.history.pushState({}, "", "/");
});
