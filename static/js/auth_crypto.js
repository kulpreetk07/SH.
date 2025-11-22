// auth_crypto.js

console.log("auth_crypto.js LOADED");

// helpers: arrayBuffer <-> hex
function bufToHex(buffer) {
    return Array.from(new Uint8Array(buffer)).map(b => b.toString(16).padStart(2, "0")).join("");
}
function hexToBuf(hex) {
    if (hex.length % 2) throw new Error("Invalid hex");
    const len = hex.length / 2;
    const arr = new Uint8Array(len);
    for (let i = 0; i < len; i++) {
        arr[i] = parseInt(hex.substr(i * 2, 2), 16);
    }
    return arr.buffer;
}

async function deriveVerifier(password, saltHex, iterations = 150000, keyLength = 32) {
    // returns hex of derived key (PBKDF2-SHA256)
    const enc = new TextEncoder();
    const passKey = enc.encode(password);
    const salt = hexToBuf(saltHex);

    const baseKey = await crypto.subtle.importKey(
        "raw", passKey, {name: "PBKDF2"}, false, ["deriveBits"]
    );

    const derivedBits = await crypto.subtle.deriveBits(
        {
            name: "PBKDF2",
            salt: salt,
            iterations: iterations,
            hash: "SHA-256"
        },
        baseKey,
        keyLength * 8
    );
    return bufToHex(derivedBits);
}

async function hmacHex(keyHex, messageHex) {
    const keyBuf = hexToBuf(keyHex);
    const msgBuf = hexToBuf(messageHex);

    const cryptoKey = await crypto.subtle.importKey(
        "raw",
        keyBuf,
        { name: "HMAC", hash: "SHA-256" },
        false,
        ["sign"]
    );

    const sig = await crypto.subtle.sign("HMAC", cryptoKey, msgBuf);
    return bufToHex(sig);
}

// helper to generate salt/nonce
function genHexBytes(nBytes = 16) {
    const arr = new Uint8Array(nBytes);
    crypto.getRandomValues(arr);
    return Array.from(arr).map(b => b.toString(16).padStart(2, "0")).join("");
}
