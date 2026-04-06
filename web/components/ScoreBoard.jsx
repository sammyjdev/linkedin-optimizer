// ScoreBoard.jsx — Score gauge showing current vs projected
const ScoreBoard = ({ scores }) => {
  const { current_total, projected_total, breakdown } = scores;

  const Gauge = ({ value, max = 100, label, color }) => {
    const radius = 48;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (value / max) * circumference;
    return (
      <div className='flex flex-col items-center'>
        <svg width='120' height='120' viewBox='0 0 120 120'>
          <circle
            cx='60'
            cy='60'
            r={radius}
            fill='none'
            stroke='#e5e7eb'
            strokeWidth='10'
          />
          <circle
            cx='60'
            cy='60'
            r={radius}
            fill='none'
            stroke={color}
            strokeWidth='10'
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap='round'
            transform='rotate(-90 60 60)'
            style={{ transition: 'stroke-dashoffset 1s ease-out' }}
          />
          <text
            x='60'
            y='55'
            textAnchor='middle'
            fontSize='22'
            fontWeight='bold'
            fill='#111827'
          >
            {value}
          </text>
          <text x='60' y='72' textAnchor='middle' fontSize='11' fill='#6b7280'>
            / {max}
          </text>
        </svg>
        <span className='mt-1 text-sm font-medium text-gray-600'>{label}</span>
      </div>
    );
  };

  const gain = projected_total - current_total;

  return (
    <div className='bg-white rounded-xl shadow-sm border border-gray-200 p-6'>
      <h2 className='text-lg font-semibold text-gray-800 mb-4'>
        Profile Score
      </h2>
      <div className='flex items-center justify-around flex-wrap gap-4'>
        <Gauge value={current_total} label='Current' color='#3b82f6' />
        <div className='text-center'>
          <div className='text-2xl font-bold text-green-600'>+{gain}</div>
          <div className='text-xs text-gray-500'>potential gain</div>
          <div className='text-gray-400 text-2xl mt-1'>→</div>
        </div>
        <Gauge value={projected_total} label='Projected' color='#22c55e' />
      </div>

      {breakdown && Object.keys(breakdown).length > 0 && (
        <div className='mt-5 grid grid-cols-2 gap-2 sm:grid-cols-3'>
          {Object.entries(breakdown).map(([key, item]) => (
            <div key={key} className='bg-gray-50 rounded-lg p-2 text-xs'>
              <div className='text-gray-500 truncate'>{item.label || key}</div>
              <div className='font-semibold text-gray-800'>
                {item.score}/{item.max_score}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
