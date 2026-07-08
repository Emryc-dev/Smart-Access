function csrfToken() {
  const match = document.cookie.match(/csrftoken=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : "";
}

const smartAccessTranslations = {
  en: {
    "nav.dashboard": "Dashboard",
    "nav.documents": "Documents",
    "nav.history": "History",
    "nav.settings": "Settings",
    "nav.logout": "Logout",
    "portal.level": "Level 4 Access",
    "settings.title": "Portal Settings",
    "settings.subtitle": "Manage your enterprise identity, biometric security, and interface preferences.",
    "settings.profile": "Profile Information",
    "settings.identity": "General Identity Data",
    "settings.security": "Security",
    "settings.biometric": "Biometric Verification",
    "settings.preferences": "User Preferences",
    "settings.language": "System Language",
    "settings.languageHelp": "Preferred localization for the employee portal.",
    "settings.notifications": "Notifications",
    "settings.notificationsHelp": "Receive access approval and security status updates.",
    "settings.enabled": "Enabled",
    "settings.theme": "Interface Theme",
    "settings.themeHelp": "Enterprise dark mode optimized for secure environments.",
    "theme.dark": "Dark",
    "theme.light": "Light"
  },
  fr: {
    "nav.dashboard": "Tableau de bord",
    "nav.documents": "Documents",
    "nav.history": "Historique",
    "nav.settings": "Paramètres",
    "nav.logout": "Déconnexion",
    "portal.level": "Accès niveau 4",
    "settings.title": "Paramètres du portail",
    "settings.subtitle": "Gérez votre identité entreprise, la sécurité biométrique et les préférences d’interface.",
    "settings.profile": "Informations du profil",
    "settings.identity": "Données générales d'identité",
    "settings.security": "Sécurité",
    "settings.biometric": "Vérification biométrique",
    "settings.preferences": "Préférences utilisateur",
    "settings.language": "Langue du système",
    "settings.languageHelp": "Langue préférée pour le portail employé.",
    "settings.notifications": "Notifications",
    "settings.notificationsHelp": "Recevoir les validations d’accès et les alertes de sécurité.",
    "settings.enabled": "Activées",
    "settings.theme": "Thème de l’interface",
    "settings.themeHelp": "Mode d'affichage adapté aux environnements sécurisés.",
    "theme.dark": "Sombre",
    "theme.light": "Clair"
  }
};

function applySmartAccessLanguage(language) {
  const dictionary = smartAccessTranslations[language] || smartAccessTranslations.en;
  document.documentElement.dataset.language = language;
  document.documentElement.lang = language;
  localStorage.setItem("smartAccessLanguage", language);
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const value = dictionary[node.dataset.i18n];
    if (value) node.textContent = value;
  });
  const themeLabel = document.getElementById("theme-label");
  if (themeLabel) {
    const isLight = document.documentElement.dataset.theme === "light";
    themeLabel.textContent = dictionary[isLight ? "theme.light" : "theme.dark"];
  }
}

function applySmartAccessTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("smartAccessTheme", theme);
  const toggle = document.getElementById("theme-toggle");
  if (toggle) toggle.checked = theme === "light";
  applySmartAccessLanguage(localStorage.getItem("smartAccessLanguage") || "en");
}

async function startVideo(video) {
  if (!video) return null;
  video.classList.add("no-mirror");
  video.style.transform = "none";
  const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
  video.srcObject = stream;
  return stream;
}

document.addEventListener("click", async (event) => {
  const startButton = event.target.closest("[data-start-admin-camera]");
  if (startButton) {
    const video = document.getElementById("admin-video");
    await startVideo(video);
  }

  const captureButton = event.target.closest("[data-capture-admin-face]");
  if (captureButton) {
    const video = document.getElementById("admin-video");
    const canvas = document.getElementById("admin-canvas");
    const field = document.getElementById("id_face_capture");
    if (!video || !canvas || !field || !video.videoWidth) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.drawImage(video, 0, 0);
    field.value = canvas.toDataURL("image/jpeg", 0.92);
    captureButton.innerHTML = '<span class="material-symbols-outlined">check_circle</span>Face captured';
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const savedTheme = localStorage.getItem("smartAccessTheme") || "dark";
  const savedLanguage = localStorage.getItem("smartAccessLanguage") || "en";
  const themeToggle = document.getElementById("theme-toggle");
  const languageSelector = document.getElementById("language-selector");
  const clickableRows = document.querySelectorAll(".clickable-row[data-href]");

  applySmartAccessTheme(savedTheme);
  applySmartAccessLanguage(savedLanguage);

  if (themeToggle) {
    themeToggle.checked = savedTheme === "light";
    themeToggle.addEventListener("change", () => {
      applySmartAccessTheme(themeToggle.checked ? "light" : "dark");
    });
  }

  if (languageSelector) {
    languageSelector.value = savedLanguage;
    languageSelector.addEventListener("change", () => {
      applySmartAccessLanguage(languageSelector.value);
    });
  }

  clickableRows.forEach((row) => {
    const navigate = () => {
      if (row.dataset.href) {
        window.location.href = row.dataset.href;
      }
    };

    row.addEventListener("click", (event) => {
      if (event.target.closest("a, button, input, select, textarea, label")) {
        return;
      }
      navigate();
    });

    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        navigate();
      }
    });
  });
});
