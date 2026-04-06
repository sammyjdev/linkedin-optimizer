// ProgressBar.jsx — Shows overall checklist completion percentage
const ProgressBar = ({ completed, total }) => {
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;
  return (
    <div className='w-full'>
      <div className='flex justify-between text-sm text-gray-600 mb-1'>
        <span>Progress</span>
        <span>
          {completed}/{total} actions completed ({pct}%)
        </span>
      </div>
      <div className='w-full bg-gray-200 rounded-full h-3'>
        <div
          className='bg-blue-600 h-3 rounded-full transition-all duration-500'
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
};
