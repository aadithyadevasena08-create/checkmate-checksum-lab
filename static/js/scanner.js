"use strict";

window.CheckmateScanner = (() => {
  let stream = null;
  let timer = null;
  let detector = null;

  const supportedFormats = [
    "ean_13",
    "ean_8",
    "upc_a",
    "upc_e",
    "code_128",
    "itf",
    "data_matrix",
  ];

  function isSupported() {
    return "BarcodeDetector" in window;
  }

  async function start(video, onDetected, onStatus) {
    if (!isSupported()) {
      throw new Error("This browser does not support BarcodeDetector.");
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      throw new Error("Camera access is not available in this browser.");
    }
    if (
      location.protocol !== "https:" &&
      location.hostname !== "localhost" &&
      location.hostname !== "127.0.0.1"
    ) {
      throw new Error("Camera access needs HTTPS or localhost.");
    }
    const available = await BarcodeDetector.getSupportedFormats();
    const formats = supportedFormats.filter((format) =>
      available.includes(format),
    );
    detector = new BarcodeDetector({
      formats: formats.length ? formats : available,
    });
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: "environment" } },
      audio: false,
    });
    video.srcObject = stream;
    await video.play();
    onStatus("Camera active · looking for a barcode");
    timer = window.setInterval(async () => {
      if (!detector || video.readyState < 2) return;
      try {
        const codes = await detector.detect(video);
        if (codes.length && codes[0].rawValue) onDetected(codes[0].rawValue);
      } catch (_error) {
        onStatus("Camera active · move closer or adjust the light");
      }
    }, 350);
  }

  function stop(video, onStatus) {
    if (timer) window.clearInterval(timer);
    timer = null;
    detector = null;
    if (stream) stream.getTracks().forEach((track) => track.stop());
    stream = null;
    if (video) {
      video.pause();
      video.srcObject = null;
    }
    if (onStatus) onStatus("Camera is off");
  }

  return { isSupported, start, stop };
})();
