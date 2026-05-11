import {
  Badge,
  Card,
  Divider,
  H1,
  H2,
  H3,
  Stack,
  Table,
  Text,
  useHostTheme,
} from 'cursor/canvas';

const FILE_TARGET = 'src/models/train_model_advanced.py';
const DATA_TARGET = 'data/processed/durian_features_v3_all_columns.csv';

export default function TrainModelAdvancedHardenedRewritePlan() {
  const theme = useHostTheme();

  const rows = [
    [
      '1',
      'Define an explicit acoustic feature whitelist',
      'Replace permissive df.drop("Label") logic with a schema-driven column list. Reject any unexpected helper/metadata columns before training.',
      'Blocks source-file, group, label-string, path, and index leakage.',
    ],
    [
      '2',
      'Validate numeric conversion and finiteness',
      'Coerce every selected feature to numeric, then fail fast if any NaN or Inf remains. Emit the first offending column and row for forensic traceability.',
      'Prevents silent model corruption and hard-to-debug estimator failures.',
    ],
    [
      '3',
      'Create an untouched 20% held-out test split by group',
      'Use GroupShuffleSplit before any CV. Split once into train and test using group_id/source_file boundaries, and never let the test set participate in feature engineering, SMOTE, or tuning.',
      'Restores a real generalization estimate for the paper.',
    ],
    [
      '4',
      'Run all cross-validation only on the training partition',
      'Keep StratifiedGroupKFold/GroupKFold inside the training partition only. Pass the training groups explicitly into cross_validate and cross_val_predict.',
      'Preserves fold isolation and avoids contamination from the held-out test set.',
    ],
    [
      '5',
      'Keep preprocessing and SMOTE fold-local',
      'Retain StandardScaler and SMOTE inside imblearn.pipeline.Pipeline so fit happens only on each training fold.',
      'Maintains leakage-safe validation behavior.',
    ],
    [
      '6',
      'Retrain the chosen model on the full training partition only',
      'After model selection, fit the final pipeline on all training data, then score exactly once on the untouched test set.',
      'Separates model selection from final evaluation.',
    ],
    [
      '7',
      'Persist a richer metadata artifact',
      'Record whitelist columns, row counts, fold strategy, held-out test size, group key, and invalid-value checks in training metadata.',
      'Makes the pipeline auditable in a scientific review.',
    ],
  ];

  const codePathRows = [
    ['Data ingestion', DATA_TARGET, 'Whitelisted numeric-only feature load with finite-value checks'],
    ['Model training', FILE_TARGET, 'Group-aware CV, SMOTE-local pipelines, held-out test evaluation'],
    ['Reporting', FILE_TARGET, 'Metadata, fold summaries, and final test metrics'],
  ];

  return (
    <Stack gap={20} style={{ padding: 20, color: theme.foreground }}>
      <Stack gap={8}>
        <Badge tone="warning">Hardened rewrite plan</Badge>
        <H1>train_model_advanced.py</H1>
        <Text tone="secondary">
          This plan upgrades the pipeline from cross-validated comparison to a stricter,
          paper-safe evaluation flow with explicit feature whitelisting, fail-fast data
          validation, and an untouched held-out test split.
        </Text>
      </Stack>

      <GridLikeSummary />

      <Divider />

      <H2>Line-by-line implementation plan</H2>
      <Table
        headers={['Step', 'Change', 'What to do in code', 'Why it matters']}
        rows={rows}
      />

      <Divider />

      <H2>Targeted refactor map</H2>
      <Table
        headers={['Area', 'Primary file', 'Expected result']}
        rows={codePathRows}
      />

      <Divider />

      <H2>Concrete rewrite sequence</H2>
      <Stack gap={12}>
        <StepCard
          title="A. Replace permissive feature extraction"
          body="Add a dedicated acoustic feature whitelist, verify all expected columns exist, and refuse any unexpected non-acoustic columns rather than silently training on them."
        />
        <StepCard
          title="B. Add forensic data validation immediately after read_csv"
          body="Convert each feature column with pd.to_numeric(errors='coerce'), then assert that no NaN or infinite values remain. Log the first bad cell to make corrupt CSV rows debuggable."
        />
        <StepCard
          title="C. Insert a group-aware holdout split before CV"
          body="Create a GroupShuffleSplit 80/20 partition using the same group key logic already present in the script. Only the training partition may enter cross-validation and model selection."
        />
        <StepCard
          title="D. Preserve leakage-safe pipelines"
          body="Keep StandardScaler and SMOTE inside the imblearn pipeline so both are fit inside each training fold only. Do not prefit any transformer on the full dataset."
        />
        <StepCard
          title="E. Add final untouched test evaluation"
          body="After selecting the best model using training-only CV, refit on the full training partition and evaluate once on the held-out test set. Save those metrics separately from CV scores."
        />
      </Stack>

      <Divider />

      <H2>Audit checkpoints to verify after the rewrite</H2>
      <Stack gap={8}>
        <Text>• The loaded feature matrix contains only whitelisted acoustic columns.</Text>
        <Text>• Any NaN, Inf, or non-numeric feature value causes an immediate failure.</Text>
        <Text>• No row from the held-out test set is used in preprocessing, SMOTE, tuning, or feature selection.</Text>
        <Text>• Cross-validation operates only on the training partition with group isolation intact.</Text>
        <Text>• The final report includes both CV metrics and a one-time test metric.</Text>
      </Stack>

      <Divider />

      <H3>Recommended acceptance criteria</H3>
      <Stack gap={8}>
        <Text>1. The script refuses to run if an unexpected metadata column appears in the CSV.</Text>
        <Text>2. The script refuses to run if any selected feature contains NaN or Inf after coercion.</Text>
        <Text>3. The held-out test groups never appear in cross-validation folds.</Text>
        <Text>4. The final test score is computed exactly once, after model selection is finished.</Text>
      </Stack>
    </Stack>
  );
}

function GridLikeSummary() {
  return (
    <Card>
      <Stack gap={12}>
        <H2>Scope summary</H2>
        <Text>
          The core risk is not the learner itself; it is the data boundary. The rewrite
          makes the boundary explicit by constraining feature columns, validating the
          numeric matrix, and separating model selection from final testing.
        </Text>
        <Stack gap={8}>
          <Text tone="secondary">Input file</Text>
          <Text>{DATA_TARGET}</Text>
          <Text tone="secondary">Primary script</Text>
          <Text>{FILE_TARGET}</Text>
        </Stack>
      </Stack>
    </Card>
  );
}

function StepCard({ title, body }: { title: string; body: string }) {
  return (
    <Card>
      <Stack gap={8}>
        <H3>{title}</H3>
        <Text>{body}</Text>
      </Stack>
    </Card>
  );
}
