import { Feelings } from "./client.js";

export async function consume(client: Feelings) {
  const state = await client.process({ event: { kind: "joy" } });
  const { secondary_emotions, intensity, assertiveness, verbosity, precision } =
    state.expression;
  const n: number =
    intensity +
    assertiveness +
    state.appraisals[0].significance +
    state.appraisals[0].prior_count +
    state.traces.joy.duration +
    (secondary_emotions.hope ?? 0);
  const data = await client.exportData();
  const ids: string[] = data.history?.map((item) => item.id) ?? [];
  return { n, ids, precision, verbosity };
}
