// ChecklistItem.jsx — A single action with checkbox and optional textarea
const MAX_TEXTAREA_CHARS = 10000;

const ChecklistItem = ({ action, state, onChange }) => {
  const {
    id,
    title,
    description,
    exact_text,
    priority,
    estimated_time,
    points_gain,
    impact,
  } = action;
  const completed = state?.completed ?? false;
  const userText = state?.user_text ?? '';

  const handleToggle = () => {
    onChange(id, { completed: !completed, user_text: userText });
  };

  const handleTextChange = (e) => {
    const val = e.target.value.slice(0, MAX_TEXTAREA_CHARS);
    onChange(id, { completed, user_text: val });
  };

  return (
    <div
      className={`border rounded-lg p-4 mb-3 transition-all ${completed ? 'bg-green-50 border-green-200' : 'bg-white border-gray-200'}`}
    >
      <div className='flex items-start gap-3'>
        <input
          type='checkbox'
          checked={completed}
          onChange={handleToggle}
          className='mt-1 h-4 w-4 rounded border-gray-300 text-blue-600 cursor-pointer'
          aria-label={`Mark "${title}" as done`}
        />
        <div className='flex-1 min-w-0'>
          <div className='flex flex-wrap items-center gap-2 mb-1'>
            <span
              className={`text-xs font-semibold px-2 py-0.5 rounded-full badge-${priority}`}
            >
              {priority}
            </span>
            {estimated_time && (
              <span className='text-xs text-gray-500'>⏱ {estimated_time}</span>
            )}
            {points_gain > 0 && (
              <span className='text-xs text-green-700 font-medium'>
                +{points_gain} pts
              </span>
            )}
          </div>
          <h4
            className={`font-semibold text-sm ${completed ? 'line-through text-gray-400' : 'text-gray-800'}`}
          >
            {title}
          </h4>
          <p className='text-sm text-gray-600 mt-1'>{description}</p>

          {exact_text && (
            <div className='mt-2 bg-blue-50 border border-blue-200 rounded p-2 text-sm text-blue-800'>
              <span className='font-medium text-xs text-blue-500 block mb-0.5'>
                Suggested text:
              </span>
              {exact_text}
            </div>
          )}

          <p className='text-xs text-gray-400 mt-2 italic'>💡 {impact}</p>

          {!completed && (
            <div className='mt-3'>
              <label className='text-xs text-gray-500 block mb-1'>
                Paste your updated text here (after making the change):
              </label>
              <textarea
                value={userText}
                onChange={handleTextChange}
                rows={3}
                maxLength={MAX_TEXTAREA_CHARS}
                placeholder='Cole aqui o texto que você aplicou...'
                className='w-full text-sm border border-gray-300 rounded p-2 resize-y text-gray-700'
              />
              <div className='text-right text-xs text-gray-400'>
                {userText.length}/{MAX_TEXTAREA_CHARS}
              </div>
            </div>
          )}

          {completed && userText && (
            <div className='mt-2 diff-after rounded p-2 text-sm text-gray-700'>
              <span className='text-xs font-medium text-green-600 block mb-0.5'>
                Applied:
              </span>
              {userText}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
