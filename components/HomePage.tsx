/**
 * Home page content for the Ephemeral-OS hypervisor interface.
 * Displays system overview and quick-action entry points.
 */

import { SystemStats } from "../lib/db";

interface StatCardProps {
  label: string;
  value: string | number;
  description: string;
}

function StatCard({ label, value, description }: StatCardProps) {
  return (
    <div className="stat-card" role="region" aria-label={label}>
      <span className="stat-card__value">{value}</span>
      <span className="stat-card__label">{label}</span>
      <span className="stat-card__desc">{description}</span>
    </div>
  );
}

interface QuickActionProps {
  title: string;
  href: string;
  description: string;
}

function QuickAction({ title, href, description }: QuickActionProps) {
  return (
    <a href={href} className="quick-action" data-testid="quick-action">
      <span className="quick-action__title">{title}</span>
      <span className="quick-action__desc">{description}</span>
    </a>
  );
}

const QUICK_ACTIONS: QuickActionProps[] = [
  {
    title: "Create Virtual Machine",
    href: "/vms/new",
    description: "Provision a new VM with custom CPU and memory settings.",
  },
  {
    title: "Manage Network",
    href: "/networking",
    description: "Configure virtual networks and firewall rules.",
  },
  {
    title: "View Storage",
    href: "/storage",
    description: "Browse and manage virtual disk images.",
  },
];

interface HomePageProps {
  stats: SystemStats;
}

export default function HomePage({ stats }: HomePageProps) {
  return (
    <main className="home-page" role="main">
      <header className="home-page__header">
        <h1 className="home-page__title">Ephemeral-OS Dashboard</h1>
        <p className="home-page__subtitle">
          Lightweight hypervisor management interface
        </p>
      </header>

      <section className="home-page__stats" aria-label="System statistics">
        <StatCard
          label="Total VMs"
          value={stats.totalVms}
          description="Registered virtual machines"
        />
        <StatCard
          label="Running"
          value={stats.runningVms}
          description="Currently active VMs"
        />
        <StatCard
          label="Memory Used"
          value={`${stats.usedMemoryMb} MB`}
          description={`of ${stats.totalMemoryMb} MB allocated`}
        />
      </section>

      <section className="home-page__actions" aria-label="Quick actions">
        <h2 className="home-page__section-title">Quick Actions</h2>
        <div className="quick-action-grid">
          {QUICK_ACTIONS.map((action) => (
            <QuickAction key={action.href} {...action} />
          ))}
        </div>
      </section>
    </main>
  );
}
