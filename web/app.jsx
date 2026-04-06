// app.jsx — Main application root
// Loaded last; all components are already defined via prior <script> tags.

const STORAGE_KEY = 'linkedin-optimizer-checklist';

const App = () => {
  const [analysis, setAnalysis] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [fetchError, setFetchError] = React.useState(null);
  const [tab, setTab] = React.useState('analysis');
  const [checklist, setChecklist] = React.useState(new Map());
  const [showExport, setShowExport] = React.useState(false);

  // Load analysis from API on mount
  React.useEffect(() => {
    fetch('/api/analysis')
      .then((r) => {
        if (r.status === 404) throw new Error('no_analysis');
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => {
        setAnalysis(data);
        // Restore checklist from localStorage
        try {
          const saved = localStorage.getItem(STORAGE_KEY);
          if (saved) {
            setChecklist(new Map(JSON.parse(saved)));
          }
        } catch (_) {}
        setLoading(false);
      })
      .catch((e) => {
        setFetchError(
          e.message === 'no_analysis' ? 'no_analysis' : 'load_error',
        );
        setLoading(false);
      });
  }, []);

  // Persist checklist to localStorage whenever it changes
  React.useEffect(() => {
    if (checklist.size > 0) {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify([...checklist]));
      } catch (_) {}
    }
  }, [checklist]);

  const handleChecklistChange = (actionId, state) => {
    setChecklist((prev) => new Map(prev).set(actionId, state));
  };

  // Compute total actions across all sections
  const allActions = React.useMemo(() => {
    if (!analysis) return [];
    return analysis.sections.flatMap((s) => s.actions);
  }, [analysis]);

  const completedCount = React.useMemo(
    () => [...checklist.values()].filter((s) => s.completed).length,
    [checklist],
  );
  const totalCount = allActions.length;
  const allDone = totalCount > 0 && completedCount === totalCount;

  if (loading) {
    return (
      <div className='min-h-screen flex items-center justify-center'>
        <div className='text-gray-500 text-lg'>Loading analysis…</div>
      </div>
    );
  }

  if (fetchError === 'no_analysis') {
    return (
      <div className='min-h-screen flex items-center justify-center p-8'>
        <div className='bg-white border border-yellow-200 rounded-xl shadow-sm p-8 max-w-md text-center'>
          <div className='text-4xl mb-4'>🔍</div>
          <h1 className='text-xl font-semibold text-gray-800 mb-2'>
            No analysis found
          </h1>
          <p className='text-gray-600 text-sm'>
            Run{' '}
            <code className='bg-gray-100 rounded px-1'>
              python main.py analyze output/questionnaire_filled.md
            </code>{' '}
            first, then refresh this page.
          </p>
        </div>
      </div>
    );
  }

  if (fetchError) {
    return (
      <div className='min-h-screen flex items-center justify-center p-8'>
        <div className='bg-white border border-red-200 rounded-xl shadow-sm p-8 max-w-md text-center'>
          <div className='text-4xl mb-4'>⚠️</div>
          <h1 className='text-xl font-semibold text-gray-800 mb-2'>
            Failed to load analysis
          </h1>
          <p className='text-gray-600 text-sm'>
            Make sure the server is running and try refreshing.
          </p>
        </div>
      </div>
    );
  }

  const tabs = [
    { id: 'analysis', label: '📋 Analysis' },
    { id: 'keywords', label: '🔑 Keywords' },
    { id: 'simulation', label: '🔍 Boolean Search' },
    { id: 'before_after', label: '↔️ Before/After' },
  ];

  return (
    <div className='min-h-screen bg-gray-50'>
      {/* Header */}
      <header className='bg-white border-b border-gray-200 px-4 py-3 sticky top-0 z-40 shadow-sm'>
        <div className='max-w-4xl mx-auto flex items-center justify-between flex-wrap gap-2'>
          <h1 className='text-lg font-bold text-gray-800'>
            LinkedIn Profile Optimizer
          </h1>
          <div className='w-64'>
            <ProgressBar completed={completedCount} total={totalCount} />
          </div>
        </div>
      </header>

      <main className='max-w-4xl mx-auto px-4 py-6 space-y-5'>
        {/* Score board */}
        <ScoreBoard scores={analysis.scores} />

        {/* Top 3 priority actions */}
        {analysis.top3_actions && analysis.top3_actions.length > 0 && (
          <div className='bg-white border border-blue-200 rounded-xl shadow-sm p-5'>
            <h2 className='text-base font-semibold text-gray-800 mb-3'>
              ⭐ Top 3 Priority Actions
            </h2>
            <ol className='space-y-2'>
              {analysis.top3_actions.map((t) => {
                const section = analysis.sections.find(
                  (s) => s.id === t.section_id,
                );
                const action = section?.actions.find(
                  (a) => a.id === t.action_id,
                );
                return (
                  <li key={t.rank} className='flex gap-3 items-start text-sm'>
                    <span className='flex-shrink-0 w-6 h-6 rounded-full bg-blue-600 text-white text-xs flex items-center justify-center font-bold'>
                      {t.rank}
                    </span>
                    <div>
                      <span className='font-medium text-gray-800'>
                        {action?.title || t.action_id}
                      </span>
                      <span className='text-gray-400 ml-2 text-xs'>
                        ({section?.title})
                      </span>
                      <p className='text-gray-500 text-xs mt-0.5'>{t.impact}</p>
                    </div>
                  </li>
                );
              })}
            </ol>
          </div>
        )}

        {/* Tab navigation */}
        <div className='flex border-b border-gray-200 overflow-x-auto'>
          {tabs.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-4 py-2 text-sm font-medium whitespace-nowrap border-b-2 transition-colors ${
                tab === t.id
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Tab content */}
        {tab === 'analysis' && (
          <div>
            {analysis.sections.map((section) => (
              <SectionAnalysis
                key={section.id}
                section={section}
                checklist={checklist}
                onChecklistChange={handleChecklistChange}
              />
            ))}
          </div>
        )}

        {tab === 'keywords' && (
          <KeywordCloud marketKeywords={analysis.market_keywords} />
        )}

        {tab === 'simulation' && (
          <BooleanSimulation items={analysis.boolean_simulation} />
        )}

        {tab === 'before_after' && (
          <BeforeAfter sections={analysis.sections} checklist={checklist} />
        )}

        {/* Export section */}
        <div className='bg-white border border-gray-200 rounded-xl shadow-sm p-5'>
          <h2 className='text-base font-semibold text-gray-800 mb-2'>
            🔄 Generate Re-Analysis File
          </h2>
          <p className='text-sm text-gray-500 mb-4'>
            {allDone
              ? 'All actions complete! You can now export for re-analysis.'
              : `Complete all ${totalCount} actions to unlock export (${completedCount}/${totalCount} done).`}
          </p>
          <button
            onClick={() => setShowExport(true)}
            disabled={!allDone}
            className={`px-5 py-2 rounded-lg text-sm font-medium transition ${
              allDone
                ? 'bg-blue-600 text-white hover:bg-blue-700'
                : 'bg-gray-200 text-gray-400 cursor-not-allowed'
            }`}
            aria-disabled={!allDone}
          >
            📥 Export for Re-Analysis
          </button>
        </div>
      </main>

      {showExport && (
        <ExportModal
          analysis={analysis}
          checklist={checklist}
          onClose={() => setShowExport(false)}
        />
      )}
    </div>
  );
};

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(React.createElement(App));
