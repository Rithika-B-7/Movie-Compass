import { Globe, Mail, MessageCircle } from 'lucide-react'
import Logo from '../ui/Logo'

const FOOTER_LINKS = [
  {
    heading: 'Explore',
    links: ['Trending', 'Top Rated', 'Upcoming', 'Genres'],
  },
  {
    heading: 'Account',
    links: ['Profile', 'Watchlist', 'Ratings', 'Settings'],
  },
  {
    heading: 'Company',
    links: ['About', 'Privacy Policy', 'Terms of Service', 'Contact'],
  },
]

export default function Footer() {
  return (
    <footer className="border-t border-white/5 bg-[var(--color-surface-1)]">
      <div className="mx-auto grid max-w-7xl gap-10 px-4 py-14 sm:px-6 md:grid-cols-[1.4fr_1fr_1fr_1fr] lg:px-8">
        <div>
          <Logo size={40} />
          <p className="mt-4 max-w-xs text-sm leading-relaxed text-slate-400">
            Guiding you to the right movies — personalized recommendations
            powered by content, community, and taste.
          </p>
          <div className="mt-5 flex gap-3">
            {[Globe, Mail, MessageCircle].map((Icon, i) => (
              <a
                key={i}
                href="#"
                aria-label="Social link"
                className="flex h-9 w-9 items-center justify-center rounded-full border border-white/10 text-slate-400 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)]"
              >
                <Icon size={16} />
              </a>
            ))}
          </div>
        </div>

        {FOOTER_LINKS.map((col) => (
          <div key={col.heading}>
            <h3 className="font-display text-sm font-semibold text-white">
              {col.heading}
            </h3>
            <ul className="mt-4 space-y-2.5">
              {col.links.map((link) => (
                <li key={link}>
                  <a
                    href="#"
                    className="text-sm text-slate-400 transition hover:text-[var(--color-gold)]"
                  >
                    {link}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      <div className="border-t border-white/5 py-6 text-center text-xs text-slate-500">
        © {new Date().getFullYear()} Movie Compass. All rights reserved.
      </div>
    </footer>
  )
}
