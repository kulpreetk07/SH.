// login.js
// requires auth_crypto.js loaded BEFORE this file

document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    const result = document.getElementById("result");
    result.textContent = "Getting challenge...";

    try {
        //--------------------------------------------------------------------
        // 1) Request challenge from server
        //--------------------------------------------------------------------
        const query = new URLSearchParams({ username });
        const challengeResp = await fetch("/auth/challenge?" + query.toString(), {
            method: "GET",
            credentials: "include"
        });

        const challengeData = await challengeResp.json();
        if (!challengeResp.ok) {
            result.textContent = challengeData.message;
            return;
        }

        const { challenge_token, nonce, salt } = challengeData;

        //--------------------------------------------------------------------
        // 2) Derive verifier: PBKDF2(password, salt)
        //--------------------------------------------------------------------
        result.textContent = "Deriving verifier...";
        const verifierHex = await deriveVerifier(password, salt, 150000, 32);

        //--------------------------------------------------------------------
        // 3) Compute HMAC(verifier, nonce)
        //--------------------------------------------------------------------
        result.textContent = "Computing HMAC...";
        const hmacValue = await hmacHex(verifierHex, nonce);

        //--------------------------------------------------------------------
        // 4) Send login request with challenge_token + hmac
        //--------------------------------------------------------------------
        result.textContent = "Verifying...";

        const loginResp = await fetch("/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            credentials: "include",
            body: JSON.stringify({
                username: username,
                challenge_token: challenge_token,
                hmac: hmacValue
            })
        });

        const loginData = await loginResp.json();
        result.textContent = loginData.message;

        //--------------------------------------------------------------------
        // 5) Login successful
        //--------------------------------------------------------------------
        if (loginResp.ok) {
            console.log("Successfully logged in");
            window.location.href = "/dashboard";   // redirect if needed
        }

    } catch (err) {
        console.error(err);
        result.textContent = "Something went wrong!";
    }
});
