import { useRef, useState } from 'react'
import { BENCHMARKS, BENCHMARK_TABS } from './data/benchmarks'

/**
 * BenchmarksSection — a ranked table with thin bars.
 *
 * One accent leads: the row that matters is Chrome Silver, and every other
 * row sits in a quiet step of the neutral ramp. Each table carries a
 * caption naming where the numbers came from.
 */
export default function BenchmarksSection() {
  const [activeId, setActiveId] = useState(BENCHMARK_TABS[0].id)
  const tabRefs = useRef({})
  const active = BENCHMARKS[activeId]

  // APG tablist keys: roving tabindex means arrows must move selection+focus,
  // otherwise only the already-active tab is keyboard-reachable.
  const handleKeyDown = (event, currentIndex) => {
    let nextIndex = null
    if (event.key === 'ArrowRight') nextIndex = (currentIndex + 1) % BENCHMARK_TABS.length
    else if (event.key === 'ArrowLeft')
      nextIndex = (currentIndex - 1 + BENCHMARK_TABS.length) % BENCHMARK_TABS.length
    else if (event.key === 'Home') nextIndex = 0
    else if (event.key === 'End') nextIndex = BENCHMARK_TABS.length - 1
    if (nextIndex == null) return

    event.preventDefault()
    const nextTab = BENCHMARK_TABS[nextIndex]
    setActiveId(nextTab.id)
    tabRefs.current[nextTab.id]?.focus()
  }

  return (
    <>
      <div className="lx-tabs" role="tablist" aria-label="Benchmark sets">
        {BENCHMARK_TABS.map((tab, index) => (
          <button
            key={tab.id}
            type="button"
            role="tab"
            id={`bench-tab-${tab.id}`}
            ref={(el) => {
              tabRefs.current[tab.id] = el
            }}
            aria-selected={tab.id === active.id}
            aria-controls={`bench-panel-${tab.id}`}
            tabIndex={tab.id === active.id ? 0 : -1}
            className="lx-tab"
            onClick={() => setActiveId(tab.id)}
            onKeyDown={(event) => handleKeyDown(event, index)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div
        key={active.id}
        className="lx-bench"
        data-lead={active.id === BENCHMARK_TABS[0].id ? 'true' : undefined}
        role="tabpanel"
        id={`bench-panel-${active.id}`}
        aria-labelledby={`bench-tab-${active.id}`}
        tabIndex={0}
      >
        <div className="lx-bench__head">
          <h3 className="lx-h3">{active.title}</h3>
          <p className="lx-body-sm lx-bench__desc">{active.desc}</p>
        </div>

        {active.metrics.map((metric, index) => (
          <div
            key={metric.label}
            className={`lx-bench__row${metric.lead ? ' lx-bench__row--lead' : ''}`}
          >
            <span className="lx-bench__label">{metric.label}</span>
            <span className="lx-bench__value">
              {metric.value}
              {metric.suffix}
            </span>
            <span className="lx-bench__track" aria-hidden="true">
              <span
                className="lx-bench__fill"
                style={{ width: metric.width, '--bar-index': index }}
              />
            </span>
            <span className="lx-bench__note">{metric.note}</span>
          </div>
        ))}

        <p className="lx-bench__caption">
          {active.note}{' '}
          {active.runLink && (
            <>
              <a href={active.runLink.href} target="_blank" rel="noreferrer noopener">
                {active.runLink.linkText}
              </a>
              {' · '}
            </>
          )}
          {active.link && (
            <a href={active.link.href} target="_blank" rel="noreferrer noopener">
              {active.link.linkText}
            </a>
          )}
        </p>
      </div>
    </>
  )
}
