import logo from '../../assets/logo/movie-compass-logo.png'

export default function Logo({ size = 40, showWordmark = true, className = '' }) {
  return (
    <div className={`flex items-center gap-2.5 ${className}`}>
      <img
        src={logo}
        alt="Movie Compass"
        width={size}
        height={size}
        className="rounded-full object-cover shadow-[var(--shadow-glow-gold)]"
      />
      {showWordmark && (
        <span className="font-display text-lg font-semibold tracking-tight">
          <span className="text-current">Movie</span>{' '}
          <span className="text-gradient-gold">Compass</span>
        </span>
      )}
    </div>
  )
}
