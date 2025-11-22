// ==================== API CONFIG ====================

const API_BASE_URL = localStorage.getItem("API_BASE_URL") || "http://127.0.0.1:5000";

// ==================== UNIVERSAL API WRAPPER ====================
//
// Automatically decides when to send "Content-Type"
// Automatically includes cookies in every request
//
async function apiCall(endpoint, options = {}) {
  try {
    const isFormData = options.body instanceof FormData;

    const headers = isFormData
      ? { ...(options.headers || {}) } // No Content-Type for FormData
      : { "Content-Type": "application/json", ...(options.headers || {}) };

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      credentials: "include", // ALWAYS send cookies
      headers,
    });

    const data = await response.json();
    if (!response.ok || data.error) throw new Error(data.error || "API request failed");
    return data;

  } catch (error) {
    console.error("API Error:", error);
    throw error;
  }
}



// ==================== AUTH ====================

function initAuthForms() {
  const signUpButton = document.querySelector("#new-account .Sign-up");
  const signInButton = document.querySelector("#login-account .Sign-up");

  // REGISTER
  if (signUpButton) {
    signUpButton.addEventListener("click", async (e) => {
      e.preventDefault();

      const email = document.getElementById("email-up").value.trim();
      const password = document.getElementById("password-up").value;
      const policyChecked = document.getElementById("policy-up").checked;

      if (!email || !password) return alert("Please fill in all fields");
      if (!policyChecked) return alert("Please agree to the terms");

      signUpButton.disabled = true;
      signUpButton.textContent = "Signing up...";

      try {
        const data = await apiCall("/auth/register", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });

        alert("Registration successful!");
        localStorage.setItem("user_id", data.user_id);
        localStorage.setItem("user_email", data.email);

        setTimeout(() => (window.location.href = "/index.html"), 500);

      } catch (err) {
        alert("Registration failed: " + err.message);

      } finally {
        signUpButton.disabled = false;
        signUpButton.textContent = "Sign-Up";
      }
    });
  }

  // LOGIN
  if (signInButton) {
    signInButton.addEventListener("click", async (e) => {
      e.preventDefault();

      const email = document.getElementById("email-in").value.trim();
      const password = document.getElementById("password-in").value;

      if (!email || !password) return alert("Please fill in all fields");

      signInButton.disabled = true;
      signInButton.textContent = "Signing in...";

      try {
        const data = await apiCall("/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });

        alert("Login successful!");
        localStorage.setItem("user_id", data.user_id);
        localStorage.setItem("user_email", data.email);

        setTimeout(() => (window.location.href = "/index.html"), 500);

      } catch (err) {
        alert("Login failed: " + err.message);

      } finally {
        signInButton.disabled = false;
        signInButton.textContent = "Sign-In";
      }
    });
  }
}



// ==================== SELL FORM ====================

function initSellForm() {
  const sellForm = document.querySelector(".sell-form");
  const listButton = document.querySelector(".list-btn");
  const uploadButton = document.getElementById("upload-images");

  let selectedFiles = [];
  let selectedCondition = "";

  if (!listButton) return;

  // IMAGE UPLOAD
  if (uploadButton) {
    const fileInput = document.createElement("input");
    fileInput.type = "file";
    fileInput.accept = "image/png,image/jpeg,image/jpg";
    fileInput.multiple = true;
    fileInput.style.display = "none";
    document.body.appendChild(fileInput);

    uploadButton.addEventListener("click", (e) => {
      e.preventDefault();
      fileInput.click();
    });

    fileInput.addEventListener("change", (e) => {
      selectedFiles = Array.from(e.target.files).slice(0, 4);
      uploadButton.textContent = `${selectedFiles.length} Image(s) Selected`;
      uploadButton.style.backgroundColor = "#28a745";
    });
  }

  // CONDITION MAPPING
  const conditionMap = {
    "Brand New": 1,
    "Like New": 2,
    "Mint Condition": 3,
    "Gently Used": 4,
    "Used": 5,
    "For Parts": 6,
  };

  document.querySelectorAll(".tag-cnd").forEach((tag) => {
    tag.addEventListener("click", () => {
      document.querySelectorAll(".tag-cnd").forEach((t) => t.classList.remove("selected"));
      tag.classList.add("selected");
      selectedCondition = tag.textContent.trim();
    });
  });

  // SUBMIT FORM
  listButton.addEventListener("click", async (e) => {
    e.preventDefault();

    const pname = document.getElementById("item-title").value.trim();
    const price = document.getElementById("item-price").value;
    const description = document.getElementById("item-description").value.trim();
    const location = document.getElementById("location").value.trim();

    if (!pname || !price || !description || !location || !selectedCondition)
      return alert("Please fill in all required fields.");

    const formData = new FormData();
    formData.append("pname", pname);
    formData.append("condition", conditionMap[selectedCondition]);
    formData.append("price", price);
    formData.append("category", "Electronics");
    formData.append("description", description);
    formData.append("location", location);
    formData.append("quantity", 1);

    selectedFiles.forEach((f) => formData.append("images", f));

    listButton.disabled = true;
    listButton.textContent = "Listing...";

    try {
      const data = await apiCall("/sell", {
        method: "POST",
        body: formData,
      });

      alert(`Product listed successfully!\nID: ${data.product_id}`);
      showQRCodeModal(data.nano_tag.qr_code, data.product_id);
      sellForm.reset();

    } catch (err) {
      alert("Failed to list product: " + err.message);

    } finally {
      listButton.disabled = false;
      listButton.textContent = "List Item";
    }
  });
}



// ==================== QR MODAL ====================

function showQRCodeModal(qrCode, productId) {
  const modal = document.createElement("div");
  modal.style.cssText = `
    position:fixed;top:0;left:0;width:100%;height:100%;
    background:rgba(0,0,0,0.8);display:flex;justify-content:center;align-items:center;z-index:9999;
  `;

  modal.innerHTML = `
    <div style="background:white;padding:2rem;border-radius:8px;text-align:center;">
      <h3>Your Product QR Code</h3>
      <img src="data:image/png;base64,${qrCode}" style="max-width:200px;margin:1rem;">
      <p>ID: ${productId}</p>
      <button id="activate" style="background:#28a745;color:white;padding:0.5rem 1rem;border:none;border-radius:6px;">Activate</button>
      <button id="close" style="background:#6c757d;color:white;padding:0.5rem 1rem;border:none;border-radius:6px;">Close</button>
    </div>
  `;

  document.body.appendChild(modal);

  modal.querySelector("#activate").addEventListener("click", async () => {
    try {
      await apiCall(`/products/activate/${productId}`, {
        method: "POST",
      });

      alert("Product activated successfully!");
      modal.remove();
      showContent("feed");

    } catch (err) {
      alert("Activation failed: " + err.message);
    }
  });

  modal.querySelector("#close").addEventListener("click", () => modal.remove());
}



// ==================== PRODUCT FEED ====================

let feedLoaded = false;

async function loadProductFeed() {
  if (feedLoaded) return;
  feedLoaded = true;

  try {
    const data = await apiCall("/products/feed");

    const feedSection = document.querySelector("#feed .items-grid");
    if (!feedSection) return;

    feedSection.innerHTML = "";

    data.products.forEach((product) => {
      feedSection.appendChild(createProductCard(product));
    });

  } catch (err) {
    console.error("Failed to load products:", err);
  }
}



function createProductCard(product) {
  const article = document.createElement("article");

  const imageSrc =
    product.images?.length > 0
      ? product.images[0]
      : "Assets/Images/placeholder.jpeg";

  article.innerHTML = `
    <img src="${imageSrc}" alt="${product.title}" onerror="this.src='/static/img/placeholder.png'">
    <figcaption>
      <button onclick="toggleWatchlist('${product.product_id}')">
        ❤️
      </button>
    </figcaption>
    <div class="card-info">
      <h4>${product.title}</h4>
      <h6>General</h6>
    </div>
    <button class="place">${product.location}</button>
    <div class="card-btn">
      <button class="price-tag">$${product.price}</button>
      <div class="btn-grp">
        <button class="view_details" onclick="viewProductDetails('${product.product_id}')">View Details</button>
      </div>
    </div>
  `;

  return article;
}



// ==================== PRODUCT DETAILS ====================

async function viewProductDetails(productId) {
  try {
    const data = await apiCall(`/products/${productId}`);
    const product = data.product;

    const verified = data.blockchain_verified
      ? "✓ Verified on Blockchain"
      : "Not verified";

    const modal = document.createElement("div");
    modal.style.cssText = `
      position:fixed;top:0;left:0;width:100%;height:100%;
      background:rgba(0,0,0,0.8);display:flex;justify-content:center;align-items:center;z-index:9999;
    `;

    modal.innerHTML = `
      <div style="background:white;padding:2rem;border-radius:8px;max-width:600px;overflow-y:auto;">
        <h2>${product.title}</h2>
        <img src="${product.images[0]}" style="max-width:100%;border-radius:6px;" onerror="this.src='/static/img/placeholder.png'">
        <p><strong>Price:</strong> $${product.price}</p>
        <p><strong>Location:</strong> ${product.location}</p>
        <p><strong>Condition:</strong> ${product.condition}</p>
        <p style="color:#28a745">${verified}</p>
        <button onclick="this.closest('div').parentElement.remove()" style="margin-top:1rem;">Close</button>
      </div>
    `;

    document.body.appendChild(modal);

  } catch (err) {
    alert("Failed to load product: " + err.message);
  }
}



// ==================== WATCHLIST ====================

function toggleWatchlist(productId) {
  let watchlist = JSON.parse(localStorage.getItem("watchlist") || "[]");

  if (watchlist.includes(productId)) {
    watchlist = watchlist.filter((id) => id !== productId);
    alert("Removed from watchlist");
  } else {
    watchlist.push(productId);
    alert("Added to watchlist");
  }

  localStorage.setItem("watchlist", JSON.stringify(watchlist));
}



// ==================== INIT ====================

document.addEventListener("DOMContentLoaded", () => {
  console.log("Marketplace Loaded");
  initAuthForms();

  if (document.querySelector(".sell-form")) initSellForm();
  if (document.getElementById("feed")) loadProductFeed();

  const userId = localStorage.getItem("user_id");
  if (userId) updateUIForLoggedInUser(localStorage.getItem("user_email"));
});



function updateUIForLoggedInUser(name) {
  const userButton = document.querySelector(".user");
  if (userButton) {
    userButton.title = `Logged in as ${name}`;
    userButton.style.border = "2px solid #28a745";
  }
}



// ==================== EXPORT FUNCTIONS ====================

window.viewProductDetails = viewProductDetails;
window.toggleWatchlist = toggleWatchlist;
window.loadProductFeed = loadProductFeed;
