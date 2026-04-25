import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import SchedulePage from './pages/SchedulePage'
import WindowPage from './pages/WindowPage'
import CareerPage from './pages/CareerPage'
import ProfilePage from './pages/ProfilePage'
import PlacesPage from './pages/PlacesPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout>
                <Navigate to="/schedule" replace />
              </Layout>
            </ProtectedRoute>
          }
        />

        {[
          { path: '/schedule', element: <SchedulePage /> },
          { path: '/window',   element: <WindowPage /> },
          { path: '/career',   element: <CareerPage /> },
          { path: '/places',   element: <PlacesPage /> },
          { path: '/profile',  element: <ProfilePage /> },
        ].map(({ path, element }) => (
          <Route
            key={path}
            path={path}
            element={
              <ProtectedRoute>
                <Layout>{element}</Layout>
              </ProtectedRoute>
            }
          />
        ))}

        <Route path="*" element={<Navigate to="/schedule" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
