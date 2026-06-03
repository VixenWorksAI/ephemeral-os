import OsImageSelector from "../../components/OsImageSelector";
import { listOsImages } from "../../lib/os-images";

export const metadata = {
  title: "OS Image Selection — Ephemeral-OS",
  description: "Browse and execute OS images directly in system RAM",
};

export default function OsImagesPage() {
  const images = listOsImages();

  return (
    <main className="os-images-page" role="main">
      <header className="os-images-page__header">
        <h1 className="os-images-page__title">OS Image Selection</h1>
        <p className="os-images-page__subtitle">
          Select an OS image to execute directly in system RAM — no data is persisted.
        </p>
      </header>
      <OsImageSelector images={images} />
    </main>
  );
}
