interface Props {
  value: string;
  unit: string;
  requiresUnit: boolean;
  onChange: (value: string, unit: string) => void;
  locked: boolean;
}

export default function NumericInput({ value, unit, requiresUnit, onChange, locked }: Props) {
  return (
    <fieldset disabled={locked}>
      <legend>Your answer</legend>
      <label>
        Number
        <input inputMode="decimal" value={value} onChange={(e) => onChange(e.target.value, unit)} />
      </label>
      {requiresUnit && (
        <label>
          Unit
          <input value={unit} onChange={(e) => onChange(value, e.target.value)} />
        </label>
      )}
    </fieldset>
  );
}
