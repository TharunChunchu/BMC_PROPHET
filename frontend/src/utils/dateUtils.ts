export const formatTimestamp = (timestamp: number | undefined): string => {
  if (!timestamp || isNaN(timestamp)) return timestamp?.toString() || '';
  
  const date = new Date(timestamp * 1000);
  if (isNaN(date.getTime())) return timestamp.toString();
  
  const dateStr = date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  });
  
  const timeStr = date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  });
  
  return `${dateStr} ${timeStr}`;
};

export const formatRelativeTime = (timestamp: number | string | undefined): string => {
  if (!timestamp) return timestamp?.toString() || '';
  let ts = typeof timestamp === 'string' ? parseInt(timestamp, 10) : timestamp;
  if (isNaN(ts)) return timestamp.toString();
  const date = new Date(ts * 1000);
  if (isNaN(date.getTime())) return timestamp.toString();
  
  const dateStr = date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  });
  
  const timeStr = date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  });
  
  return `${dateStr} ${timeStr}`;
}; 