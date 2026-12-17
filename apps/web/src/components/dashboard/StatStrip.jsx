import { Link } from 'react-router-dom'
import { ArrowUpRight } from 'lucide-react'

const FIGURES = [
  { id: 'knowledge-bases', label: 'Knowledge bases', to: '/knowledge-bases' },
  { id: 'analyses', label: 'Recent runs', to: '/playground' },
  { id: 'reliability', label: 'Mean reliability', to: null },
  { id: 'claims', label: 'Recent claims', to: '/claims' },
]

export function StatStrip({ stats }) {
  const { figures } = stats

  return (
    <section className="lx-overview" aria-label="Recent workspace metrics">
      <div className="lx-statstrip">
        {FIGURES.map(({ id, label, to }) => {
          const figure = figures[id]
          const body = (
            <>
              <span className="lx-stat__label">{label}</span>
              <span
                className={`lx-stat__value${figure.alarm ? ' lx-stat__value--alarm' : ''}`}
              >
                {figure.value}
              </span>
              <span className="lx-stat__meta">{figure.meta}</span>
            </>
          )

          if (!to) {
            return (
              <div key={id} className="lx-stat">
                {body}
              </div>
            )
          }

          return (
            <Link key={id} to={to} className="lx-stat group relative block">
              {body}
              <ArrowUpRight
                size={13}
                strokeWidth={1.5}
                aria-hidden="true"
                className="absolute right-4 top-4 text-silver-700 transition-colors group-hover:text-silver-300"
              />
            </Link>
          )
        })}
      </div>
      {stats.hasActivity && (
        <div className="lx-outcomes">
          <div className="lx-outcomes__bar" aria-hidden="true">
            {stats.outcomes.filter(item => item.count > 0).map(item => (
              <span key={item.name} style={{ flex: item.count, backgroundColor: item.color }} />
            ))}
          </div>
          <ul className="flex flex-wrap gap-x-5 gap-y-2">
            {stats.outcomes.map(item => (
              <li key={item.name} className="lx-micro inline-flex items-center gap-2">
                <span className="size-2 rounded-full" style={{ backgroundColor: item.color }} aria-hidden="true" />
                {item.name}
                <strong className="tabular-nums text-silver-100">{item.count}</strong>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  )
}
