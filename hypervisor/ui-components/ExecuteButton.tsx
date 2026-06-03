interface ExecuteButtonProps {
  imageId: string;
  disabled?: boolean;
  onExecute: (imageId: string) => void;
}

export default function ExecuteButton({
  imageId,
  disabled = false,
  onExecute,
}: ExecuteButtonProps) {
  return (
    <button
      className={`execute-btn${disabled ? " execute-btn--disabled" : ""}`}
      disabled={disabled}
      onClick={() => onExecute(imageId)}
      aria-label={`Execute OS image ${imageId} in RAM`}
      data-testid="execute-button"
      data-image-id={imageId}
      type="button"
    >
      Execute in RAM
    </button>
  );
}
