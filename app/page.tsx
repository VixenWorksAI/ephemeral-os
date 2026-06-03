/**
 * Home page — entry point shown when the hypervisor OS UI boots.
 * Fetches live system stats and renders the dashboard.
 */

import HomePage from "../components/HomePage";
import { getSystemStats } from "../lib/db";

export default function Page() {
  const stats = getSystemStats();
  return <HomePage stats={stats} />;
}
