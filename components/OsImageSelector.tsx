"use client";

import { useState } from "react";
import { OsImage, OsImageExecution, executeOsImageInRam } from "../lib/os-images";
import OsImageList from "./OsImageList";

function ValidationError({ message }: { message: string }) {
  return (
    <div className="validation-error" role="alert" data-testid="validation-error">
      {message}
    </div>
  );
}

function ExecutionStatus({ execution }: { execution: OsImageExecution | null }) {
  if (!execution) return null;
  return (
    <div
      className="execution-status"
      role="status"
      aria-live="polite"
      data-testid="execution-status"
    >
      <span className="execution-status__label">Executing in RAM:</span>
      <span className="execution-status__image-id">{execution.imageId}</span>
    </div>
  );
}

export interface OsImageSelectorProps {
  images: OsImage[];
}

export default function OsImageSelector({ images }: OsImageSelectorProps) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [activeExecution, setActiveExecution] = useState<OsImageExecution | null>(null);
  const [error, setError] = useState<string | null>(null);

  function handleSelect(id: string) {
    setSelectedId((prev) => (prev === id ? null : id));
    setError(null);
  }

  function handleExecute(imageId: string) {
    setError(null);
    try {
      const execution = executeOsImageInRam(imageId);
      setActiveExecution(execution);
    } catch {
      setError(`Failed to execute OS image: ${imageId}`);
    }
  }

  return (
    <section
      className="os-image-selector"
      aria-label="OS Image Selector"
      data-testid="os-image-selector"
    >
      {error && <ValidationError message={error} />}
      <OsImageList
        images={images}
        selectedId={selectedId}
        onSelect={handleSelect}
        onExecute={handleExecute}
      />
      <ExecutionStatus execution={activeExecution} />
    </section>
  );
}
