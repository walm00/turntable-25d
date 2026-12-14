// Unitless phases and world-space triggers. No renderer or DOM required.
(function (root) {
  "use strict";
  class Transport {
    constructor(seconds, onEnded = () => {}) {
      if (!Number.isFinite(seconds) || seconds <= 0) throw RangeError("Expected seconds > 0");
      this.seconds = seconds;
      this.onEnded = onEnded;
      this.phase = 0;
      this.speed = 1;
      this.playing = false;
    }
    seek(phase) {
      if (!Number.isFinite(phase)) throw RangeError("Invalid phase");
      this.phase = Math.min(1, Math.max(0, phase));
      if (this.phase === 1) this.pause();
    }
    play() {
      if (this.phase === 1) this.phase = 0;
      this.playing = true;
    }
    pause() { this.playing = false; }
    replay() { this.phase = 0; this.play(); }
    tick(dt) {
      if (!this.playing || !Number.isFinite(dt) || dt <= 0) return;
      if (!(this.speed > 0 && Number.isFinite(this.speed))) throw RangeError("Invalid speed");
      this.seek(this.phase + dt * this.speed / this.seconds);
      if (this.phase === 1) this.onEnded();
    }
    index(count) {
      if (!Number.isInteger(count) || count < 1) throw RangeError("Expected a positive frame count");
      return Math.min(count-1, Math.floor(this.phase*count));
    }
  }

  // Seed with spawn state so starting inside a zone does not award an entry.
  class Entry {
    constructor(inside = false) { this.inside = !!inside; }
    update(inside) {
      const entered = !!inside && !this.inside;
      this.inside = !!inside;
      return entered;
    }
  }

  // Use for a detached widget only. In an engine, call its existing update method.
  function mountLoop(update, release = () => {}) {
    let previous, handle, disposed = false;
    const stop = () => { previous = undefined; cancelAnimationFrame(handle); release(); };
    function frame(now) {
      if (disposed || document.hidden) return;
      const dt = previous == null ? 0 : Math.max(0, (now-previous)/1000);
      previous = now;
      update(dt);
      if (!disposed) handle = requestAnimationFrame(frame);
    }
    function visibility() {
      stop();
      if (!disposed && !document.hidden) handle = requestAnimationFrame(frame);
    }
    window.addEventListener("blur", release);
    document.addEventListener("visibilitychange", visibility);
    visibility();
    return () => {
      if (disposed) return;
      disposed = true;
      window.removeEventListener("blur", release);
      document.removeEventListener("visibilitychange", visibility);
      stop();
    };
  }
  const api = {Transport, Entry, mountLoop};
  if (typeof module !== "undefined") module.exports = api;
  else root.TurntableHost = api;
})(globalThis);
