export type Voice = {
  style: string;
  pitch_multiplier: number;
  speed_multiplier: number;
  volume_multiplier: number;
  pause_ms: number;
  turn_delay_ms: number;
  laughter: boolean;
  sigh: boolean;
  emphasis: string;
  warmth: number;
  excitement: number;
  hesitation: boolean;
  calmness: number;
  yield_floor: boolean;
};
export type Signal = {
  kind: string;
  target?: "assistant" | "user" | "other" | "general";
  intensity?: number;
  confidence?: number;
  context?: "general" | "professional" | "support" | "quoted" | "playful";
  novelty?: number;
  responsibility?: number;
  expectation?: number;
  relevance?: number;
};
export type Interaction = {
  message?: string;
  event?: Signal | Signal[];
  event_id?: string;
  audio?: {
    classification?: Signal;
    loudness?: number;
    pitch_variation?: number;
    speaking_rate?: number;
    interruptions?: number;
    silence_ms?: number;
  };
};
export type Profile = { name: string; traits: Record<string, number> };
export type State = {
  schema_version: 1;
  emotions: Record<string, number>;
  mood: string;
  dimensions: Record<string, number>;
  response_guidance: string;
  voice_guidance: Voice;
  personality: string;
  expression: {
    tone: string;
    warmth: number;
    primary_emotion: string;
    expressed: Record<string, number>;
  };
  relationship: Record<string, number>;
  traces: Record<string, unknown>;
  appraisals: Signal[];
};
export class Feelings {
  constructor(
    private token: string,
    private base = "http://127.0.0.1:8765",
  ) {}
  private async send<T>(
    path: string,
    method = "GET",
    body?: unknown,
  ): Promise<T> {
    const r = await fetch(this.base + "/v1/" + path, {
      method,
      headers: {
        Authorization: "Bearer " + this.token,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
      redirect: "error",
    });
    if (!r.ok) throw new Error("AI-Feelings HTTP " + r.status);
    return r.json() as Promise<T>;
  }
  process(input: Interaction) {
    return this.send<State>("interactions", "POST", input);
  }
  state() {
    return this.send<State>("state");
  }
  mood() {
    return this.send<{ mood: string }>("mood");
  }
  voice() {
    return this.send<Voice>("voice-guidance");
  }
  personality() {
    return this.send<Profile>("personality");
  }
  setPersonality(personality: string | Record<string, number>) {
    return this.send<Profile>("personality", "PUT", { personality });
  }
  exportData() {
    return this.send<Record<string, unknown>>("export");
  }
  forget() {
    return this.send<{ ok: boolean }>("memory", "DELETE");
  }
  reset() {
    return this.send<{ ok: boolean }>("reset", "POST");
  }
  health() {
    return this.send<{ status: string }>("health");
  }
}
