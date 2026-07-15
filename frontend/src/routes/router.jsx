import { createBrowserRouter } from 'react-router-dom'
import RootLayout from '../components/layout/RootLayout'
import Home from '../pages/Home'
import Login from '../pages/Login'
import Register from '../pages/Register'
import NotFound from '../pages/NotFound'
import Discover from '../pages/Discover'
import MovieDetail from '../pages/MovieDetail'
import Recommendations from '../pages/Recommendations'
import Watchlist from '../pages/Watchlist'
import Profile from '../pages/Profile'
import Assistant from '../pages/Assistant'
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
      { path: 'recommendations', element: <Recommendations /> },
      { path: 'assistant', element: <Assistant /> },
      {
        element: <ProtectedRoute />,
        children: [
          { path: 'watchlist', element: <Watchlist /> },
          { path: 'profile', element: <Profile /> },
        ],
      },
      { path: '*', element: <NotFound /> },
    ],
  },
])
