document.addEventListener("DOMContentLoaded", async () => {
  const video = document.getElementById("face-video");
  const canvas = document.getElementById("face-canvas");
  const button = document.getElementById("start-scan");
  const message = document.getElementById("scan-message");
  if (!video || !button) return;

  try {
    await startVideo(video);
    video.classList.add("no-mirror");
    video.style.transform = "none";
  } catch (error) {
    message.textContent = "Camera access is required for facial login.";
    message.classList.add("error");
  }

  button.addEventListener("click", async () => {
    message.className = "scan-message";
    if (!video.videoWidth) {
      message.textContent = "Camera is not ready yet.";
      message.classList.add("error");
      return;
    }
    button.disabled = true;
    message.textContent = "Scanning biometric profile...";
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.drawImage(video, 0, 0);

    const data = new FormData();
    data.append("image", canvas.toDataURL("image/jpeg", 0.92));

    try {
      const response = await fetch(button.dataset.scanUrl, {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken() },
        body: data
      });
      const result = await response.json();
      if (result.ok) {
        message.textContent = "Identity confirmed. Opening secure portal...";
        message.classList.add("success");
        window.location.href = result.redirect;
      } else {
        message.textContent = result.message || "Face recognition failed.";
        message.classList.add("error");
        button.disabled = false;
      }
    } catch (error) {
      message.textContent = "Unable to contact recognition service.";
      message.classList.add("error");
      button.disabled = false;
    }
  });
});
