export default function Spinner({ text = 'Загрузка...' }: { text?: string }) {
  return (
    <div className="spinner-wrap">
      <div className="spinner" />
      <p className="spinner-text">{text}</p>
    </div>
  )
}
