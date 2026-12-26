import { useMemo } from 'react'
import { Activity } from 'lucide-react'
import ReliabilityAreaChart from '@/components/charts/ReliabilityAreaChart'
import { format } from 'date-fns'
import { normalizeScore } from '@/lib/claimState'

const WINDOWS = [
  { id: '10', label: 'Last 10' },
  { id: '20', label: 'Last 20' },
  { id: 'all', label: 'Loaded' },
]

export function ReliabilityChart({ analyses, historyWindow, setHistoryWindow }) {
  const answered = useMemo(
    () =>
      (analyses || []).filter(
        (analysis) =>
          analysis.status === 'completed' &&
          normalizeScore(analysis.reliability?.score) !== null,
      ),
    [analyses],
  )

  const timelineData = useMemo(() => {
    if (!answered.length) return []

    const limit = historyWindow === 'all' ? answered.length : Number(historyWindow)
    const chronologicalSlice = answered.slice(0, limit).reverse()

    return chronologicalSlice.map((analysis, index) => {
      // Chart contract is 0–100; normalizeScore makes the input scale-proof
      // (raw *100 doubles a score the backend already sent as 0–100).
      const scoreValue = Math.round(normalizeScore(analysis.reliability.score) * 1000) / 10
      const createdDate = Number.isFinite(Date.parse(analysis.created_at))
        ? new Date(analysis.created_at)
        : null

      return {
        id: analysis.id,
        runLabel: `#${index + 1}`,
        time: createdDate ? format(createdDate, 'HH:mm') : '—',
        fullTime: createdDate ? format(createdDate, 'MMM dd, HH:mm:ss') : 'Time unavailable',
        score: scoreValue,
        status: analysis.reliability.status || 'Unreported',
        query: analysis.query || 'Untitled analysis',
      }
    })
  }, [answered, historyWindow])

  const excluded = (analyses?.length ?? 0) - answered.length

  return (
    <section className="lx-panel-block" aria-labelledby="reliability-heading">
      <div className="lx-panel-block__head">
        <div>
          <h2 id="reliability-heading" className="lx-panel-block__title">
            Reliability progression
          </h2>
          <p className="lx-micro mt-1">
            Scores for delivered answers, oldest to newest
          </p>
        </div>

        <div className="lx-tabs" role="group" aria-label="History window">
          {WINDOWS.map((window) => (
            <button
              key={window.id}
              type="button"
              className="lx-tab"
              aria-pressed={historyWindow === window.id}
              onClick={() => setHistoryWindow(window.id)}
            >
              {window.label}
              {window.id === 'all' && answered.length ? ` (${answered.length})` : ''}
            </button>
          ))}
        </div>
      </div>

      <div className="lx-panel-block__body">
        {timelineData.length ? (
          <ReliabilityAreaChart data={timelineData} />
        ) : (
          <div className="lx-empty">
            <Activity size={22} strokeWidth={1.5} className="lx-empty__icon" aria-hidden="true" />
            <p className="lx-empty__title">No delivered answers yet</p>
            <p className="lx-empty__body">
              {excluded > 0
                ? `${excluded} ${excluded === 1 ? 'run' : 'runs'} without a delivered score, so there is nothing to plot. The curve starts when the pipeline returns an answer.`
                : 'Run an analysis in the playground to start the reliability progression curve.'}
            </p>
          </div>
        )}
      </div>

      {excluded > 0 && timelineData.length > 0 && (
        <div className="lx-panel-block__foot">
          <p className="lx-micro">
            {excluded} {excluded === 1 ? 'run' : 'runs'} without a delivered score
            and are not plotted.
          </p>
        </div>
      )}
    </section>
  )
}
