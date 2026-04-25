import { Routes, Route, Navigate } from 'react-router-dom'
import Today from './pages/Today'
import Career from './pages/Career'
import Program from './pages/Program'
import Window from './pages/Window'
import Evening from './pages/Evening'
import Layout from './components/Layout'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Navigate to="/today" replace />} />
        <Route path="/today"   element={<Today />} />
        <Route path="/career"  element={<Career />} />
        <Route path="/program" element={<Program />} />
        {/* P2 — реализуется в волне 3 */}
        <Route path="/window"  element={<Window />} />
        <Route path="/evening" element={<Evening />} />
      </Route>
    </Routes>
  )
}
