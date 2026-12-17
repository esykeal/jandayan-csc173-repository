const STORAGE_PREFIX = 'airpictionary.trial.v1.';
const trials = new Map();

export function saveTrial(trial) {
  trials.set(trial.id, trial);
  try {
    localStorage.setItem(STORAGE_PREFIX + trial.id, JSON.stringify(trial));
    return true;
  } catch {
    return false;
  }
}

export function recordedTrials() {
  try {
    for (const key of Object.keys(localStorage)) {
      if (!key.startsWith(STORAGE_PREFIX)) continue;
      const trial = JSON.parse(localStorage.getItem(key));
      if (trial && Array.isArray(trial.samples)) trials.set(trial.id, trial);
    }
  } catch {
    // Results from this visit can still be exported.
  }
  return [...trials.values()].sort((left, right) => left.started_at.localeCompare(right.started_at));
}

export function trialsToCsv(trials) {
  const rows = [[
    'trial_id', 'participant_code', 'prompt', 'started_at_utc', 'end_reason',
    'trial_duration_seconds', 'first_stroke_seconds', 'first_correct_seconds',
    'sample_type', 'checkpoint_seconds', 'elapsed_seconds',
    'top1_label', 'top1_confidence', 'top2_label', 'top2_confidence',
    'top3_label', 'top3_confidence', 'top1_correct', 'top3_correct',
  ]];
  for (const trial of trials) {
    const final = trial.samples.at(-1);
    for (const sample of trial.samples) {
      const [[first, firstConfidence] = [], [second, secondConfidence] = [], [third, thirdConfidence] = []] =
        sample.predictions;
      rows.push([
        trial.id, trial.participant, trial.prompt, trial.started_at, trial.end_reason,
        final.elapsed_seconds, trial.first_stroke_seconds, trial.first_correct_seconds,
        sample === final ? 'final' : 'checkpoint', sample.checkpoint_seconds, sample.elapsed_seconds,
        first, firstConfidence, second, secondConfidence, third, thirdConfidence,
        Number(first === trial.prompt), Number(sample.predictions.some(([label]) => label === trial.prompt)),
      ]);
    }
  }
  return rows.map(row => row.map(value => '"' + String(value ?? '').replaceAll('"', '""') + '"').join(',')).join('\r\n');
}

export function downloadTrials(trials) {
  const url = URL.createObjectURL(new Blob([trialsToCsv(trials)], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'airpictionary-trials-' + new Date().toISOString().slice(0, 10) + '.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
