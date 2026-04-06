// ExportModal.jsx — Export re-analysis JSON/Markdown/Text when all actions complete
const ExportModal = ({ analysis, checklist, onClose }) => {
  const [format, setFormat] = React.useState('json');
  const [saved, setSaved] = React.useState(false);
  const [error, setError] = React.useState(null);
  const [saving, setSaving] = React.useState(false);

  const buildReanalysisJSON = () => {
    const changes = [];
    analysis.sections.forEach((section) => {
      section.actions.forEach((action) => {
        const state = checklist.get(action.id);
        if (state) {
          changes.push({
            action_id: action.id,
            section_id: section.id,
            original_text: action.exact_text || action.description,
            new_text: state.user_text || '',
            completed: state.completed,
          });
        }
      });
    });

    return {
      type: 're-analysis',
      previous_score: analysis.scores.current_total,
      changes_made: changes,
      updated_profile: analysis._original_profile || {},
      original_analysis: {
        experiences: analysis._original_experiences || [],
        skills: analysis._original_skills || [],
        certifications: analysis._original_certifications || [],
        recommendations: analysis._original_recommendations || [],
        reference_jds: analysis._original_reference_jds || [],
      },
      context: analysis._original_context || {},
    };
  };

  const buildMarkdown = () => {
    const data = buildReanalysisJSON();
    const lines = [
      '# Re-Analysis Input',
      '',
      `Previous Score: ${data.previous_score}/100`,
      '',
      '## Changes Made',
      '',
    ];
    data.changes_made.forEach((c) => {
      lines.push(
        `### ${c.action_id} (${c.section_id}) — ${c.completed ? '✅ Done' : '⬜ Skipped'}`,
      );
      if (c.new_text) {
        lines.push(`**Updated text:** ${c.new_text}`);
      }
      lines.push('');
    });
    return lines.join('\n');
  };

  const buildPlainText = () => {
    const data = buildReanalysisJSON();
    return (
      `LINKEDIN PROFILE OPTIMIZER — RE-ANALYSIS\n` +
      `Previous Score: ${data.previous_score}/100\n\n` +
      data.changes_made
        .map(
          (c) =>
            `[${c.completed ? 'DONE' : 'SKIP'}] ${c.action_id}: ${c.new_text || '(no text)'}`,
        )
        .join('\n')
    );
  };

  const getContent = () => {
    if (format === 'json')
      return JSON.stringify(buildReanalysisJSON(), null, 2);
    if (format === 'md') return buildMarkdown();
    return buildPlainText();
  };

  const getMime = () => {
    if (format === 'json') return 'application/json';
    if (format === 'md') return 'text/markdown';
    return 'text/plain';
  };

  const getFilename = () => {
    if (format === 'json') return 're-analysis_input.json';
    if (format === 'md') return 're-analysis_input.md';
    return 're-analysis_input.txt';
  };

  const handleDownload = () => {
    const content = getContent();
    const blob = new Blob([content], { type: getMime() });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = getFilename();
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleSaveToServer = async () => {
    if (format !== 'json') {
      handleDownload();
      return;
    }
    setSaving(true);
    setError(null);
    try {
      const resp = await fetch('/api/export', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(buildReanalysisJSON()),
      });
      if (!resp.ok) {
        const data = await resp.json().catch(() => ({}));
        setError(data.detail || `Server error ${resp.status}`);
      } else {
        setSaved(true);
      }
    } catch (e) {
      setError('Failed to reach server. Use Download instead.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div
      className='fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50 p-4'
      role='dialog'
      aria-modal='true'
      aria-label='Export for Re-Analysis'
    >
      <div className='bg-white rounded-2xl shadow-2xl w-full max-w-lg'>
        <div className='flex justify-between items-center px-6 py-4 border-b'>
          <h2 className='text-lg font-semibold text-gray-800'>
            🔄 Export for Re-Analysis
          </h2>
          <button
            onClick={onClose}
            className='text-gray-400 hover:text-gray-700 text-xl leading-none'
          >
            &times;
          </button>
        </div>

        <div className='px-6 py-5 space-y-4'>
          <p className='text-sm text-gray-600'>
            All actions marked complete! Export this file and run{' '}
            <code className='bg-gray-100 rounded px-1 text-xs'>
              python main.py analyze output/re-analysis_input.json
            </code>{' '}
            for a comparative re-analysis.
          </p>

          <div>
            <label className='text-sm font-medium text-gray-700 block mb-2'>
              Format:
            </label>
            {[
              ['json', 'JSON (recommended)'],
              ['md', 'Markdown'],
              ['txt', 'Plain Text'],
            ].map(([val, label]) => (
              <label
                key={val}
                className='flex items-center gap-2 mb-1 cursor-pointer'
              >
                <input
                  type='radio'
                  name='format'
                  value={val}
                  checked={format === val}
                  onChange={() => setFormat(val)}
                  className='accent-blue-600'
                />
                <span className='text-sm text-gray-700'>{label}</span>
              </label>
            ))}
          </div>

          {saved && (
            <div className='bg-green-50 border border-green-200 rounded p-3 text-sm text-green-700'>
              ✅ Saved to <code>output/re-analysis_input.json</code>. Run
              analyze command to continue.
            </div>
          )}
          {error && (
            <div className='bg-red-50 border border-red-200 rounded p-3 text-sm text-red-700'>
              {error}
            </div>
          )}
        </div>

        <div className='flex gap-3 px-6 pb-5 justify-end'>
          <button
            onClick={handleDownload}
            className='px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50 transition'
          >
            📥 Download
          </button>
          <button
            onClick={handleSaveToServer}
            disabled={saving}
            className='px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition'
          >
            {saving ? 'Saving…' : '💾 Save to output/'}
          </button>
        </div>
      </div>
    </div>
  );
};
