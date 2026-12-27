import MathText from "./MathText";

interface Props {
  options: { id: string; text: string }[];
  selected: string | null;
  onSelect: (id: string) => void;
  locked: boolean;
  correctId: string | null; // known only after answering
}

export default function MultipleChoice({ options, selected, onSelect, locked, correctId }: Props) {
  return (
    <fieldset disabled={locked}>
      <legend>Choose one answer</legend>
      {options.map((option) => (
        <label key={option.id} className="choice">
          <input type="radio" name="option" checked={selected === option.id} onChange={() => onSelect(option.id)} />
          <span>
            <MathText text={option.text} />
          </span>
          {correctId === option.id && <strong> ✓ Correct answer</strong>}
          {correctId && selected === option.id && correctId !== option.id && <strong> ✗ Your answer</strong>}
        </label>
      ))}
    </fieldset>
  );
}
