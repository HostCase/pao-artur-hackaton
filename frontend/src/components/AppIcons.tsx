/**
 * AppIcons — полный набор SVG-иконок для приложения.
 * Стиль: 24×24, stroke-based, strokeWidth 1.75, round caps/joins, currentColor.
 * Не использовать для иконок вуза ЛЭТИ — они в LetiEmblem/LetiLogo.
 */

type P = { size?: number; className?: string }

const base = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.75,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
}

// ── Время / маршруты ─────────────────────────────────────────────────────

export function IconClock({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 3" />
    </svg>
  )
}

export function IconWalking({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="12" cy="4.5" r="1.8" />
      <path d="M9 9.5l1.5 3.5 2 1.5 1.5 4" />
      <path d="M9 9.5c1-.5 2.5-.5 3.5 0l1 2-2.5 1.5" />
      <path d="M7.5 20l2-4" />
    </svg>
  )
}

export function IconHome({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M3 10.5L12 3l9 7.5V21a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V10.5z" />
      <path d="M9 22V12h6v10" />
    </svg>
  )
}

export function IconGraduation({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 3L2 8l10 5 10-5-10-5z" />
      <path d="M6 10.5v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5" />
      <path d="M20 8v5" />
      <circle cx="20" cy="14" r="1" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function IconRefresh({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M4 12a8 8 0 0 1 13.6-5.7L20 9" />
      <path d="M20 12a8 8 0 0 1-13.6 5.7L4 15" />
      <path d="M4 9v-4h4" />
      <path d="M20 15v4h-4" />
    </svg>
  )
}

export function IconMapPin({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 2C8.5 2 5.5 4.9 5.5 8.6c0 5.8 6.5 12.8 6.5 12.8s6.5-7 6.5-12.8C18.5 4.9 15.5 2 12 2z" />
      <circle cx="12" cy="8.6" r="2.2" strokeWidth={1.5} />
    </svg>
  )
}

export function IconMapRoute({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <rect x="2" y="2" width="6" height="6" rx="2" />
      <rect x="16" y="16" width="6" height="6" rx="2" />
      <path d="M5 8v3a4 4 0 0 0 4 4h6a4 4 0 0 1 4 4v0" />
    </svg>
  )
}

export function IconNavigation({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M3 12L21 3l-9 18-2-8-7-1z" />
    </svg>
  )
}

// ── Учёба ────────────────────────────────────────────────────────────────

export function IconBook({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M4 4h7a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H4V4z" />
      <path d="M20 4h-5a2 2 0 0 0-2 2v14a3 3 0 0 1 3-3h4V4z" />
    </svg>
  )
}

export function IconBuilding({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <rect x="3" y="3" width="18" height="18" rx="2" />
      <path d="M3 9h18" />
      <path d="M9 3v18" />
      <rect x="12" y="12" width="3" height="3" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="16" y="12" width="3" height="3" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="12" y="16" width="3" height="3" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="16" y="16" width="3" height="3" rx="0.5" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function IconTeacher({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="10" cy="7" r="3.5" />
      <path d="M2 20c0-3.9 3.6-7 8-7" />
      <path d="M18 14v6" />
      <path d="M15 17h6" />
    </svg>
  )
}

export function IconGroup({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="9" cy="7" r="3" />
      <circle cx="17" cy="7" r="2.5" />
      <path d="M1 20c0-3.5 3.6-6.3 8-6.3s8 2.8 8 6.3" />
      <path d="M17 13.5c2.4.6 4 2.4 4 4.5" />
    </svg>
  )
}

// ── События / мероприятия ────────────────────────────────────────────────

export function IconTicket({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M2 9.5A2 2 0 0 1 4 7.5h16a2 2 0 0 1 2 2v1a1.5 1.5 0 0 0 0 3v1a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-1a1.5 1.5 0 0 0 0-3v-1z" />
      <line x1="9" y1="7.5" x2="9" y2="16.5" strokeDasharray="2 2" strokeWidth={1.4} />
    </svg>
  )
}

export function IconTrophy({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M8 21h8M12 17v4" />
      <path d="M7 4H4a2 2 0 0 0-2 2v1a4 4 0 0 0 4 4h.5" />
      <path d="M17 4h3a2 2 0 0 1 2 2v1a4 4 0 0 1-4 4h-.5" />
      <path d="M7 4h10v7a5 5 0 0 1-10 0V4z" />
    </svg>
  )
}

export function IconLaptop({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <rect x="3" y="4" width="18" height="13" rx="2" />
      <path d="M1 20h22" />
      <path d="M9.5 17l1 3h3l1-3" />
    </svg>
  )
}

export function IconFire({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 22c4.4 0 8-3.6 8-8 0-3.6-2-6.4-4-8-0.4 2-1.4 3-2.6 3.4C14 7 13 4 10.8 2 10 5.6 8 7.5 7 9.5 6 11.5 5.5 13 6 15c-1-1-1.5-2.5-1.4-4C3.5 13 4 15.5 4 17c0 2.8 2 5 8 5z" />
    </svg>
  )
}

export function IconStar({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 18l-6.2 3 1.2-6.8L2 9.3l6.9-1L12 2z" />
    </svg>
  )
}

export function IconAlarm({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="12" cy="13" r="7" />
      <path d="M12 10v3.5l2 2" />
      <path d="M4.2 5.2L2 3" />
      <path d="M19.8 5.2L22 3" />
      <path d="M6.5 2.5l-2 2" />
      <path d="M17.5 2.5l2 2" />
    </svg>
  )
}

// ── Места ────────────────────────────────────────────────────────────────

export function IconCoffee({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M17 8h2a2 2 0 0 1 0 4h-2" />
      <path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V8z" />
      <path d="M6 2v2M10 2v2M14 2v2" />
    </svg>
  )
}

export function IconWifi({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M2 8.5A14 14 0 0 1 22 8.5" />
      <path d="M5.5 12.5A9 9 0 0 1 18.5 12.5" />
      <path d="M9 16.5a5 5 0 0 1 6 0" />
      <circle cx="12" cy="20" r="1" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function IconPhone({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M6.6 4H9l1.5 4-2 1.5a11 11 0 0 0 5 5L15 12.5l4 1.5v2.4A2 2 0 0 1 17 18 13 13 0 0 1 6 7a2 2 0 0 1 .6-3z" />
    </svg>
  )
}

export function IconSearch({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="11" cy="11" r="7" />
      <path d="M16.5 16.5l4 4" />
    </svg>
  )
}

export function IconDistance({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M2 12h20" />
      <path d="M5 8l-3 4 3 4" />
      <path d="M19 8l3 4-3 4" />
    </svg>
  )
}

export function IconOpenHours({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7.5v4.5l3 1.5" />
      <path d="M17 3.5l1 1.5" />
      <path d="M7 3.5L6 5" />
    </svg>
  )
}

export function IconPin({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 22s7-7 7-12a7 7 0 1 0-14 0c0 5 7 12 7 12z" />
      <circle cx="12" cy="10" r="2.5" />
    </svg>
  )
}

// ── Интерфейс ────────────────────────────────────────────────────────────

export function IconChevronUp({ size = 16, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M18 15l-6-6-6 6" />
    </svg>
  )
}

export function IconChevronDown({ size = 16, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M6 9l6 6 6-6" />
    </svg>
  )
}

export function IconArrowRight({ size = 18, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M5 12h14M13 6l6 6-6 6" />
    </svg>
  )
}

export function IconCheck({ size = 18, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M4 12l6 6L20 6" />
    </svg>
  )
}

export function IconX({ size = 18, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M6 6l12 12M18 6L6 18" />
    </svg>
  )
}

export function IconInbox({ size = 48, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M22 12h-6l-2 3H10l-2-3H2" />
      <path d="M5.5 4.8L2 12v5a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-5L18.5 4.8A2 2 0 0 0 16.8 4H7.2A2 2 0 0 0 5.5 4.8z" />
    </svg>
  )
}

export function IconSleepy({ size = 48, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <circle cx="12" cy="12" r="9" />
      <path d="M8.5 15.5a5 5 0 0 0 7 0" />
      <circle cx="9" cy="10" r="1" fill="currentColor" stroke="none" />
      <circle cx="15" cy="10" r="1" fill="currentColor" stroke="none" />
      <path d="M17 7l2-2M17 5l2 2" strokeWidth={1.4} />
    </svg>
  )
}

export function IconLock({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <rect x="5" y="11" width="14" height="11" rx="2" />
      <path d="M8 11V7a4 4 0 0 1 8 0v4" />
      <circle cx="12" cy="16" r="1.5" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function IconGift({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <rect x="3" y="9" width="18" height="13" rx="2" />
      <path d="M3 13h18" />
      <path d="M12 9v13" />
      <path d="M12 9H7.5a2.5 2.5 0 0 1 0-5C10 4 12 9 12 9z" />
      <path d="M12 9h4.5a2.5 2.5 0 0 0 0-5C14 4 12 9 12 9z" />
    </svg>
  )
}

export function IconBolt({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M13 2L4.5 13.5H11L11 22l8.5-11.5H13V2z" />
    </svg>
  )
}

export function IconRocket({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 2c3 3 4 7 4 10a4 4 0 0 1-8 0c0-3 1-7 4-10z" />
      <path d="M8 12c-2 1.5-3 3.5-3 5l3-1" />
      <path d="M16 12c2 1.5 3 3.5 3 5l-3-1" />
      <circle cx="12" cy="11" r="1.5" fill="currentColor" stroke="none" />
    </svg>
  )
}

export function IconShield({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      <path d="M12 2l9 4v5c0 5-4 9-9 11C7 20 3 16 3 11V6l9-4z" />
      <path d="M8.5 12l2.5 2.5 4.5-4.5" />
    </svg>
  )
}

export function IconCalendar({ size = 22, className = '' }: P) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className}
      fill="none" stroke="currentColor" strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="5" width="18" height="16" rx="3" />
      <path d="M16 3v4M8 3v4M3 10h18" />
      <rect x="7" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="11" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="15" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="7" y="17.5" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
      <rect x="11" y="17.5" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
    </svg>
  )
}
