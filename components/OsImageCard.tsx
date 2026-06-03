import { OsImage } from "../lib/os-images";
import ExecuteButton from "../hypervisor/ui-components/ExecuteButton";

interface OsTypeBadgeProps {
  osType: string;
}

function OsTypeBadge({ osType }: OsTypeBadgeProps) {
  return (
    <span
      className={`os-type-badge os-type-badge--${osType}`}
      data-testid="os-type-badge"
    >
      {osType}
    </span>
  );
}

interface OsImageMetaProps {
  version: string;
  sizeMb: number;
  filePath: string;
}

function OsImageMeta({ version, sizeMb, filePath }: OsImageMetaProps) {
  return (
    <dl className="os-image-card__meta" data-testid="os-image-meta">
      <dt className="visually-hidden">Version</dt>
      <dd className="os-image-card__version">{version}</dd>
      <dt className="visually-hidden">Size</dt>
      <dd className="os-image-card__size">{sizeMb} MB</dd>
      <dt className="visually-hidden">Path</dt>
      <dd className="os-image-card__path">{filePath}</dd>
    </dl>
  );
}

export interface OsImageCardProps {
  image: OsImage;
  isSelected: boolean;
  onSelect: (id: string) => void;
  onExecute: (id: string) => void;
}

export default function OsImageCard({
  image,
  isSelected,
  onSelect,
  onExecute,
}: OsImageCardProps) {
  return (
    <div
      className={`os-image-card${isSelected ? " os-image-card--selected" : ""}`}
      role="option"
      aria-selected={isSelected}
      data-testid="os-image-card"
      data-image-id={image.id}
      onClick={() => onSelect(image.id)}
    >
      <div className="os-image-card__header">
        <span className="os-image-card__name">{image.name}</span>
        <OsTypeBadge osType={image.osType} />
      </div>
      <OsImageMeta
        version={image.version}
        sizeMb={image.sizeMb}
        filePath={image.filePath}
      />
      {isSelected && (
        <div className="os-image-card__actions">
          <ExecuteButton imageId={image.id} onExecute={onExecute} />
        </div>
      )}
    </div>
  );
}
