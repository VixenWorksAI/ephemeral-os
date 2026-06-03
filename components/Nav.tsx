/**
 * Application navigation shell for Ephemeral-OS.
 * Accepts a list of NavItem descriptors making it trivially extensible.
 */

export interface NavItem {
  label: string;
  href: string;
  placeholder?: boolean;
}

export const DEFAULT_NAV_ITEMS: NavItem[] = [
  { label: "Home", href: "/" },
  { label: "OS Images", href: "/os-images" },
  { label: "Virtual Machines", href: "/vms", placeholder: true },
  { label: "Networking", href: "/networking", placeholder: true },
  { label: "Storage", href: "/storage", placeholder: true },
  { label: "Settings", href: "/settings", placeholder: true },
];

interface NavProps {
  items?: NavItem[];
  currentPath?: string;
}

function NavLink({ item, isActive }: { item: NavItem; isActive: boolean }) {
  return (
    <a
      href={item.href}
      className={`nav-link${isActive ? " nav-link--active" : ""}${item.placeholder ? " nav-link--placeholder" : ""}`}
      aria-current={isActive ? "page" : undefined}
      data-placeholder={item.placeholder ? "true" : undefined}
    >
      {item.label}
    </a>
  );
}

export default function Nav({ items = DEFAULT_NAV_ITEMS, currentPath = "/" }: NavProps) {
  return (
    <nav className="app-nav" role="navigation" aria-label="Main navigation">
      <div className="app-nav__brand">
        <a href="/" className="app-nav__logo">
          Ephemeral-OS
        </a>
      </div>
      <ul className="app-nav__links" role="list">
        {items.map((item) => (
          <li key={item.href}>
            <NavLink item={item} isActive={item.href === currentPath} />
          </li>
        ))}
      </ul>
    </nav>
  );
}
