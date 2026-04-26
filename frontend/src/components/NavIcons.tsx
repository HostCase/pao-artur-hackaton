/**
 * Кастомные SVG-иконки для навигации.
 * Стиль: 24×24, stroke-based, strokeWidth 1.75, round caps/joins, currentColor.
 */

type IconProps = { size?: number; className?: string }

const base = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.75,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
}

/** 📅 Расписание — уже хорошее, оставляем */

/** ⏳ Окна — два блока пар с «окном» (стрелкой-зазором) между ними */
export function IconWindow({ size = 22, className = '' }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      {/* левый блок пары */}
      <rect x="2" y="4" width="7" height="16" rx="2.5" />
      {/* правый блок пары */}
      <rect x="15" y="4" width="7" height="16" rx="2.5" />
      {/* двусторонняя стрелка = «окно» */}
      <path d="M10 12h4" />
      <path d="M12 9.5l-2.2 2.5 2.2 2.5" />
      <path d="M12 9.5l2.2 2.5-2.2 2.5" />
    </svg>
  )
}

/** 🎯 Мероприятия — билет/тикет с перфорацией */
export function IconEvents({ size = 22, className = '' }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      {/* контур билета */}
      <path d="M2 9.5A2 2 0 0 1 4 7.5h16a2 2 0 0 1 2 2v1a1.5 1.5 0 0 0 0 3v1a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-1a1.5 1.5 0 0 0 0-3v-1z" />
      {/* пунктир-перфорация */}
      <line x1="9" y1="7.5" x2="9" y2="16.5" strokeDasharray="2 2" strokeWidth={1.4} />
      {/* текст на билете */}
      <path d="M13 11h4" />
      <path d="M13 13.5h2.5" />
    </svg>
  )
}

/** 📍 Места — аккуратная капля-пин с внутренним кольцом */
export function IconPlaces({ size = 22, className = '' }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      {/* тело пина */}
      <path d="M12 2C8.5 2 5.5 4.9 5.5 8.6c0 5.8 6.5 12.8 6.5 12.8s6.5-7 6.5-12.8C18.5 4.9 15.5 2 12 2z" />
      {/* внутреннее кольцо */}
      <circle cx="12" cy="8.6" r="2.2" strokeWidth={1.5} />
    </svg>
  )
}

/** 👤 Профиль — контурная фигура человека */
export function IconProfile({ size = 22, className = '' }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      {/* голова */}
      <circle cx="12" cy="7.5" r="3.8" />
      {/* плечи */}
      <path d="M3.5 21c0-4.1 3.8-7.4 8.5-7.4s8.5 3.3 8.5 7.4" />
    </svg>
  )
}

/** Выйти — стрелка вправо из прямоугольника (стандартный logout) */
export function IconLogout({ size = 22, className = '' }: IconProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden className={className} {...base}>
      {/* рамка (дверь) */}
      <path d="M10 20H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h5" />
      {/* стрелка наружу */}
      <path d="M15 16.5l4.5-4.5-4.5-4.5" />
      <line x1="19.5" y1="12" x2="9" y2="12" />
    </svg>
  )
}
