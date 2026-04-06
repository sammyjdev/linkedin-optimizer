// BeforeAfter.jsx — Side-by-side comparison for completed actions that have user text
const BeforeAfter = ({ sections, checklist }) => {
  const completedWithText = [];

  sections.forEach((section) => {
    section.actions.forEach((action) => {
      const state = checklist.get(action.id);
      if (state?.completed && state?.user_text) {
        completedWithText.push({
          section: section.title,
          action,
          userText: state.user_text,
        });
      }
    });
  });

  if (completedWithText.length === 0) {
    return (
      <div className='text-gray-400 text-sm text-center py-8'>
        Complete actions and paste your updates to see before/after comparisons
        here.
      </div>
    );
  }

  return (
    <div className='space-y-5'>
      {completedWithText.map(({ section, action, userText }) => (
        <div
          key={action.id}
          className='bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden'
        >
          <div className='bg-gray-50 border-b border-gray-200 px-4 py-2 text-sm font-semibold text-gray-700'>
            {section} — {action.title}
          </div>
          <div className='grid grid-cols-1 sm:grid-cols-2 gap-0'>
            <div className='diff-before p-4'>
              <div className='text-xs font-semibold text-red-500 mb-1'>
                BEFORE
              </div>
              <p className='text-sm text-gray-700 whitespace-pre-wrap'>
                {action.exact_text || action.description}
              </p>
            </div>
            <div className='diff-after p-4'>
              <div className='text-xs font-semibold text-green-600 mb-1'>
                AFTER
              </div>
              <p className='text-sm text-gray-700 whitespace-pre-wrap'>
                {userText}
              </p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};
