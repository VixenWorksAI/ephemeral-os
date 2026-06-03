/**
 * Root layout for the Ephemeral-OS application shell.
 * Wraps every page with navigation and a centered content area.
 */

import { ReactNode } from "react";
import "./globals.css";
import Nav from "../components/Nav";

export const metadata = {
  title: "Ephemeral-OS",
  description: "Hypervisor OS management interface",
};

interface RootLayoutProps {
  children: ReactNode;
}

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="en">
      <body>
        <div className="app-layout">
          <Nav />
          <div className="app-layout__content">{children}</div>
        </div>
      </body>
    </html>
  );
}
