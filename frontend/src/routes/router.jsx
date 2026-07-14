import { createBrowserRouter } from 'react-router-dom'
import RootLayout from '../components/layout/RootLayout'
import Home from '../pages/Home'
import Login from '../pages/Login'
import Register from '../pages/Register'
import NotFound from '../pages/NotFound'
import ComingSoonPage from '../pages/ComingSoonPage'
import Discover from '../pages/Discover'
import MovieDetail from '../pages/MovieDetail'
import ProtectedRoute from './ProtectedRoute'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <RootLayout />,
    errorElement: <NotFound />,
    children: [
      { index: true, element: <Home /> },
      { path: 'login', element: <Login /> },
      { path: 'register', element: <Register /> },
      { path: 'discover', element: <Discover /> },
      { path: 'movies/:id', element: <MovieDetail /> },
      {
        path: 'recommendations',
        element: <ComingSoonPage title="Recommendations" phase="Phase 5–6 — Recommendation Engine" />,
      },
      {
        element: <ProtectedRoute />,
        children: [
          {
            path: 'watchlist',
            element: <ComingSoonPage title="Watchlist" phase="Phase 7 — Dashboard & Watchlist" />,
          },
          {
            path: 'profile',
            element: <ComingSoonPage title="Profile" phase="Phase 7 — User Dashboard" />,
          },
        ],
      },
      { path: '*', element: <NotFound /> },
    ],
  },
])
