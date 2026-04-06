// SectionAnalysis.jsx — Collapsible analysis panel for one LinkedIn section
const SectionAnalysis = ({ section, checklist, onChecklistChange }) => {
  const [open, setOpen] = React.useState(true);
  const { id, title, strengths, weaknesses, actions, algorithmic_reason } =
    section;

  return (
    <div className='bg-white border border-gray-200 rounded-xl shadow-sm mb-4 overflow-hidden'>
      <button
        className='w-full flex items-center justify-between px-5 py-4 text-left hover:bg-gray-50 transition'
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
      >
        <span className='font-semibold text-gray-800 capitalize'>{title}</span>
        <span className='text-gray-400 text-lg'>{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div className='px-5 pb-5'>
          {strengths.length > 0 && (
            <div className='mb-3'>
              <h4 className='text-xs font-semibold text-green-700 uppercase mb-1'>
                ✅ Strengths
              </h4>
              <ul className='list-disc list-inside space-y-0.5'>
                {strengths.map((s, i) => (
                  <li key={i} className='text-sm text-gray-700'>
                    {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {weaknesses.length > 0 && (
            <div className='mb-3'>
              <h4 className='text-xs font-semibold text-red-600 uppercase mb-1'>
                ❌ Weaknesses
              </h4>
              <ul className='list-disc list-inside space-y-0.5'>
                {weaknesses.map((w, i) => (
                  <li key={i} className='text-sm text-gray-700'>
                    {w}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {actions.length > 0 && (
            <div className='mb-3'>
              <h4 className='text-xs font-semibold text-blue-700 uppercase mb-2'>
                🔧 Actions
              </h4>
              {actions.map((action) => (
                <ChecklistItem
                  key={action.id}
                  action={action}
                  state={checklist.get(action.id)}
                  onChange={onChecklistChange}
                />
              ))}
            </div>
          )}

          {algorithmic_reason && (
            <div className='mt-2 bg-yellow-50 border border-yellow-200 rounded p-3 text-xs text-yellow-800'>
              <span className='font-semibold'>🧠 Algorithmic reason: </span>
              {algorithmic_reason}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
