document.addEventListener("DOMContentLoaded", async () => {

  // ==========================================
  // CONFIG
  // ==========================================
  const API = "http://127.0.0.1:8000";

  // ==========================================
  // AUTH ELEMENTS
  // ==========================================
  const authSection = document.getElementById("authSection");
  const dashboardSection = document.getElementById("dashboardSection");

  const loginView = document.getElementById("loginView");
  const signupView = document.getElementById("signupView");

  const loginBtn = document.getElementById("loginBtn");
  const signupBtn = document.getElementById("signupBtn");
  const logoutBtn = document.getElementById("logoutBtn");

  const status = document.getElementById("status");
  const aiResult = document.getElementById("aiResult");

  // ==========================================
  // SESSION STORAGE
  // ==========================================
  async function saveSession(token, user) {
    await chrome.storage.local.set({
      cargoToken: token,
      cargoUser: user
    });
  }

  async function clearSession() {
    await chrome.storage.local.remove(["cargoToken", "cargoUser"]);
  }

  async function getSession() {
    return await chrome.storage.local.get(["cargoToken", "cargoUser"]);
  }

  // ==========================================
  // API RESPONSE HANDLER
  // ==========================================
  async function readResponse(response) {
    const data = await response.json();

    if (!response.ok) {
      const message = data.detail;
      throw new Error(
        typeof message === "string"
          ? message
          : "Request failed (" + response.status + ")"
      );
    }

    return data;
  }

  // ==========================================
  // VIEW MANAGEMENT
  // ==========================================
  function showLogin() {
    authSection.classList.remove("hidden");
    dashboardSection.classList.add("hidden");

    loginView.classList.remove("hidden");
    signupView.classList.add("hidden");
  }

  function showSignup() {
    authSection.classList.remove("hidden");
    dashboardSection.classList.add("hidden");

    loginView.classList.add("hidden");
    signupView.classList.remove("hidden");
  }

  function showDashboard(user) {
    authSection.classList.add("hidden");
    dashboardSection.classList.remove("hidden");

    document.getElementById("userName").textContent = user.name;
    document.getElementById("userCompany").textContent = user.company;
  }

  function showStatus(message, isError = false) {
    const element = document.getElementById(
      dashboardSection.classList.contains("hidden")
        ? "authStatus"
        : "status"
    );

    if (element) {
      element.textContent = message;
      element.classList.toggle("error", isError);
    }
  }

  // ==========================================
  // AUTHENTICATED REQUEST HEADERS
  // ==========================================
  async function authHeaders() {
    const session = await getSession();

    if (!session.cargoToken) {
      throw new Error("Please login first");
    }

    return {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${session.cargoToken}`
    };
  }

  // ==========================================
  // LOGIN / SIGNUP NAVIGATION
  // ==========================================
  document.getElementById("showSignup")
    .addEventListener("click", (event) => {
      event.preventDefault();
      showSignup();
    });

  document.getElementById("showLogin")
    .addEventListener("click", (event) => {
      event.preventDefault();
      showLogin();
    });

  // ==========================================
  // SIGNUP
  // ==========================================
  signupBtn.addEventListener("click", async () => {

    const name = document.getElementById("signupName").value.trim();
    const email = document.getElementById("signupEmail").value.trim();
    const company = document.getElementById("signupCompany").value.trim();
    const password = document.getElementById("signupPassword").value;

    if (!name || !email || !company || !password) {
      alert("Please fill all fields");
      return;
    }

    if (password.length < 8) {
      alert("Password must contain at least 8 characters");
      return;
    }

    try {
      signupBtn.disabled = true;
      signupBtn.textContent = "Creating Account...";

      const response = await fetch(`${API}/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, company, password })
      });

      await readResponse(response);

      alert("Account created successfully! Please login.");

      document.getElementById("loginEmail").value = email;
      document.getElementById("loginPassword").value = "";

      showLogin();

    } catch (error) {
      alert("Signup Error: " + error.message);
    } finally {
      signupBtn.disabled = false;
      signupBtn.textContent = "Create Account";
    }
  });

  // ==========================================
  // LOGIN
  // ==========================================
  loginBtn.addEventListener("click", async () => {

    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;

    if (!email || !password) {
      alert("Please enter email and password");
      return;
    }

    try {
      loginBtn.disabled = true;
      loginBtn.textContent = "Signing In...";

      const response = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });

      const data = await readResponse(response);

      await saveSession(data.access_token, data.user);
      showDashboard(data.user);

    } catch (error) {
      alert("Login Error: " + error.message);
    } finally {
      loginBtn.disabled = false;
      loginBtn.textContent = "Sign In";
    }
  });

  // ==========================================
  // LOGOUT
  // ==========================================
  logoutBtn.addEventListener("click", async () => {
    await clearSession();
    showLogin();

    document.getElementById("loginPassword").value = "";
    alert("Logged out successfully!");
  });

  // ==========================================
  // TABS: Shipment / AI Scanner
  // ==========================================
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn")
        .forEach(b => b.classList.remove("active"));

      document.querySelectorAll(".tab-content")
        .forEach(c => c.classList.remove("active"));

      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.add("active");
    });
  });

  // ==========================================
  // CAPTURE CURRENT PAGE TEXT
  // ==========================================
  document.getElementById("capture")
    .addEventListener("click", async () => {

      try {
        const [tab] = await chrome.tabs.query({
          active: true,
          currentWindow: true
        });

        if (!tab || !tab.id) {
          throw new Error("Active tab not found");
        }

        const result = await chrome.scripting.executeScript({
          target: { tabId: tab.id },
          func: () => window.getSelection().toString()
        });

        document.getElementById("details").value =
          result[0].result || "";

        showStatus("Page text captured successfully!");

      } catch (error) {
        showStatus("Capture Error: " + error.message, true);
      }
    });

  // ==========================================
  // SEND TO BACKEND
  // ==========================================
  document.getElementById("send")
    .addEventListener("click", async () => {

      const shipment = document.getElementById("shipment").value.trim();
      const details = document.getElementById("details").value.trim();

      if (!shipment || !details) {
        showStatus("Enter shipment ID and details", true);
        return;
      }

      try {
        showStatus("Sending shipment data...");

        const headers = await authHeaders();

        const response = await fetch(`${API}/extension/capture`, {
          method: "POST",
          headers,
          body: JSON.stringify({ shipment_id: shipment, details })
        });

        await readResponse(response);

        showStatus("Successfully sent to CargoPilot!");

      } catch (error) {
        showStatus("Send Error: " + error.message, true);
      }
    });

  // ==========================================
  // FOUR AI AGENTS
  // ==========================================
  document.getElementById("analyze")
    .addEventListener("click", async () => {

      const shipment = document.getElementById("shipment").value.trim();
      const details = document.getElementById("details").value.trim();

      if (!shipment || !details) {
        showStatus("Enter shipment ID and document information", true);
        return;
      }

      try {
        showStatus("Four AI Agents are analyzing...");
        aiResult.textContent = "";

        const invoiceValue =
          document.getElementById("invoiceWeight").value.trim();

        const packingValue =
          document.getElementById("packingWeight").value.trim();

        const missingDocs =
          document.getElementById("missingDocs").value
            .split(",")
            .map(x => x.trim())
            .filter(Boolean);

        const headers = await authHeaders();

        const response = await fetch(`${API}/ai/analyze`, {
          method: "POST",
          headers,
          body: JSON.stringify({
            shipment_id: shipment,
            document_text: details,
            invoice: {
              weight_kg: invoiceValue === "" ? null : Number(invoiceValue)
            },
            packing_list: {
              weight_kg: packingValue === "" ? null : Number(packingValue)
            },
            missing_documents: missingDocs
          })
        });

        const data = await readResponse(response);

        aiResult.textContent = JSON.stringify(
          data.ai_analysis || data,
          null,
          2
        );

        showStatus("AI Analysis Completed!");

      } catch (error) {
        showStatus("AI Error: " + error.message, true);
      }
    });

  // ==========================================
  // ===== AI DOCUMENT SCANNER =====
  // ==========================================

  // या session मध्ये scan केलेले documents track कर
  let uploadedDocs = [];   // e.g. ["invoice", "packing_list"]

  function refreshUploadedList() {
    document.getElementById("uploadedList").innerText =
      uploadedDocs.length ? uploadedDocs.join(", ") : "none";
  }

  // Helper: scanned data आपोआप shipment fields मध्ये भर
  function autoFillShipmentFields(docType, extracted) {
    if (!extracted) return;

    // details textarea मध्ये सारांश भर
    const detailsEl = document.getElementById("details");
    if (detailsEl) {
      detailsEl.value = JSON.stringify(extracted, null, 2);
    }

    // Packing List → packingWeight
    if (docType === "packing_list" && extracted.total_weight) {
      const weightNum = parseFloat(
        String(extracted.total_weight).replace(/[^\d.]/g, "")
      );
      if (!isNaN(weightNum)) {
        document.getElementById("packingWeight").value = weightNum;
      }
    }

    // Bill of Lading → invoiceWeight (रिकामं असेल तर)
    if (docType === "bill_of_lading" && extracted.total_weight) {
      const weightNum = parseFloat(
        String(extracted.total_weight).replace(/[^\d.]/g, "")
      );
      const invEl = document.getElementById("invoiceWeight");
      if (!isNaN(weightNum) && !invEl.value) {
        invEl.value = weightNum;
      }
    }
  }

  // --- Scan Document ---
  document.getElementById("scanDoc").onclick = async function () {

    const fileInput = document.getElementById("docFile");
    const docType = document.getElementById("docType").value;
    const statusEl = document.getElementById("docStatus");
    const outEl = document.getElementById("extractedData");

    if (!fileInput.files.length) {
      alert("Please select a file first");
      return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    formData.append("document_type", docType);

    statusEl.innerText = "Scanning with AI...";
    statusEl.className = "status-line";
    outEl.classList.remove("visible");

    try {
      const response = await fetch(`${API}/extension/scan-document`, {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) throw new Error(data.detail || "Scan failed");

      outEl.innerText = JSON.stringify(data.extracted_data, null, 2);
      outEl.classList.add("visible");

      // scanned document list मध्ये add
      if (!uploadedDocs.includes(docType)) {
        uploadedDocs.push(docType);
        refreshUploadedList();
      }

      // Shipment fields आपोआप भर
      autoFillShipmentFields(docType, data.extracted_data);

      statusEl.innerText = "Document scanned ✅";
      statusEl.className = "status-line success";

    } catch (err) {
      statusEl.innerText = "Scan error: " + err.message;
      statusEl.className = "status-line error";
    }
  };

  // --- Check Missing Documents ---
  document.getElementById("checkDocs").onclick = async function () {

    const statusEl = document.getElementById("docStatus");
    const shipmentType = document.getElementById("shipmentType").value;

    if (!uploadedDocs.length) {
      statusEl.innerText = "No documents uploaded yet";
      statusEl.className = "status-line error";
      return;
    }

    const formData = new FormData();
    formData.append("shipment_type", shipmentType);
    formData.append("uploaded_documents", uploadedDocs.join(","));

    statusEl.innerText = "Checking...";
    statusEl.className = "status-line";

    try {
      const response = await fetch(`${API}/extension/check-documents`, {
        method: "POST",
        body: formData
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Check failed");

      if (data.is_complete) {
        statusEl.innerText = "✅ " + data.message;
        statusEl.className = "status-line success";
      } else {
        statusEl.innerText = "⚠️ " + data.message;
        statusEl.className = "status-line warning";
      }

    } catch (err) {
      statusEl.innerText = "Error: " + err.message;
      statusEl.className = "status-line error";
    }
  };

  // ==========================================
  // RESTORE LOGIN SESSION (सगळ्यात शेवटी)
  // ==========================================
  try {
    const session = await getSession();

    if (session.cargoToken) {

      const response = await fetch(`${API}/auth/me`, {
        headers: { "Authorization": `Bearer ${session.cargoToken}` }
      });

      const data = await readResponse(response);
      showDashboard(data.user);

    } else {
      showLogin();
    }

  } catch (error) {
    await clearSession();
    showLogin();
  }

});