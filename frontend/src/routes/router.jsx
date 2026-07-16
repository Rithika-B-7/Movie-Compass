import { createBrowserRouter } from 'react-router-dom'
import { lazy, Suspense } from 'react'
import RootLayout from '../components/layout/RootLayout'
import ProtectedRoute from './ProtectedRoute'
import { RowSkeleton } from '../components/ui/Skeleton'

// Route-level code splitting: Home ships in the main bundle (first paint),
// everything else loads on demand. This is what actually fixes the
// "chunks larger than 500kB" build warning — the alternative (raising the
// warning threshold) hides the problem instead of addressing it.
const Home = lazy(() => import('../pages/Home'))
const Login = lazy(() => import('../pages/Login'))
const Register = lazy(() => import('../pages/Register'))
const NotFound = lazy(() => import('../pages/NotFound'))
const Discover = lazy(() => import('../pages/Discover'))
const MovieDetail = lazy(() => import('../pages/MovieDetail'))
const Recommendations = lazy(() => import('../pages/Recommendations'))
const Watchlist = lazy(() => import('../pages/Watchlist'))
const Profile = lazy(() => import('../pages/Profile'))
const Assistant = lazy(() => import('../pages/Assistant'))

function PageFallback() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <RowSkeleton count={6} />
    </div>
  )
}

function withSuspense(element) {
  return <Suspense fallback={<PageFallback />}>{element}</Suspense>
}

export const router = createBrowserRouter([
  {
    path: '/',
    element: <RootLayout />,
    errorElement: withSuspense(<NotFound />),
    children: [
      { index: true, element: withSuspense(<Home />) },
      { path: 'login', element: withSuspense(<Login />) },
      { path: 'register', element: withSuspense(<Register />) },
      { path: 'discover', element: withSuspense(<Discover />) },
      { path: 'movies/:id', element: withSuspense(<MovieDetail />) },
      { path: 'recommendations', element: withSuspense(<Recommendations />) },
      { path: 'assistant', element: withSuspense(<Assistant />) },
      {
        element: <ProtectedRoute />,
        children: [
          { path: 'watchlist', element: withSuspense(<Watchlist />) },
          { path: 'profile', element: withSuspense(<Profile />) },
        ],
      },
      { path: '*', element: withSuspense(<NotFound />) },
    ],
  },
])
