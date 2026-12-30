export class Feelings {
    token;
    base;
    constructor(token, base = "http://127.0.0.1:8765") {
        this.token = token;
        this.base = base;
    }
    async send(path, method = "GET", body) {
        const r = await fetch(this.base + "/v1/" + path, {
            method,
            headers: {
                Authorization: "Bearer " + this.token,
                "Content-Type": "application/json",
            },
            body: JSON.stringify(body),
            redirect: "error",
        });
        if (!r.ok)
            throw new Error("AI-Feelings HTTP " + r.status);
        return r.json();
    }
    process(input) {
        return this.send("interactions", "POST", input);
    }
    state() {
        return this.send("state");
    }
    mood() {
        return this.send("mood");
    }
    voice() {
        return this.send("voice-guidance");
    }
    personality() {
        return this.send("personality");
    }
    setPersonality(personality) {
        return this.send("personality", "PUT", { personality });
    }
    exportData() {
        return this.send("export");
    }
    forget() {
        return this.send("memory", "DELETE");
    }
    reset() {
        return this.send("reset", "POST");
    }
    health() {
        return this.send("health");
    }
}
