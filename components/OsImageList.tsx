import { OsImage } from "../lib/os-images";
import OsImageCard from "./OsImageCard";

function EmptyState() {
  return (
    <div className="os-image-list__empty" data-testid="os-image-empty-state">
      <p>No OS images found in the configured directory.</p>
    </div>
  );
}

export interface OsImageListProps {
  images: OsImage[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onExecute: (id: string) => void;
}

export default function OsImageList({
  images,
  selectedId,
  onSelect,
  onExecute,
}: OsImageListProps) {
  if (images.length === 0) {
    return <EmptyState />;
  }

  return (
    <div
      className="os-image-list"
      role="listbox"
      aria-label="Available OS images"
      data-testid="os-image-list"
    >
      {images.map((image) => (
        <OsImageCard
          key={image.id}
          image={image}
          isSelected={image.id === selectedId}
          onSelect={onSelect}
          onExecute={onExecute}
        />
      ))}
    </div>
  );
}
