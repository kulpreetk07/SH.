// register.js
// requires auth_crypto.js to be included first

document.getElementById("registerForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();
    const dob = document.getElementById("dob").value;

    const result = document.getElementById("result");
    result.textContent = "Processing...";

    try {
        // 1. Generate a new salt for this user (16 bytes → 32 hex chars)
        const saltHex = genHexBytes(16);

        // 2. Derive password verifier using PBKDF2(password, salt)
        result.textContent = "Deriving password securely...";
        const verifierHex = await deriveVerifier(password, saltHex, 150000, 32);

        // 3. Send registration request to backend
        const response = await fetch("/auth/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "include",
            body: JSON.stringify({
                username: username,
                email: email,
                dob: dob,
                salt: saltHex,
                verifier: verifierHex
            })
        });

        const data = await response.json();
        result.textContent = data.message;

        if (response.ok) {
            console.log("User registered successfully, cookie set.");
            window.location.href = "/dashboard";
        }

    } catch (error) {
        console.error(error);
        result.textContent = "Something went wrong!";
    }
});
