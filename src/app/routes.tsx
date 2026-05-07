import { createBrowserRouter } from "react-router";
import { RootLayout } from "./components/RootLayout";
import { Login } from "./components/Login";
import { WelcomeScreen } from "./components/WelcomeScreen";
import { RoutineSetup } from "./components/RoutineSetup";
import { CoursicleSchedule } from "./components/CoursicleSchedule";
import { MorningTimeline } from "./components/MorningTimeline";
import { TrafficNotification } from "./components/TrafficNotification";
import { MorningReminder } from "./components/MorningReminder";

export const router = createBrowserRouter([
  {
    element: <RootLayout />,
    children: [
      {
        path: "/",
        element: <Login />,
      },
      {
        path: "/welcome",
        element: <WelcomeScreen />,
      },
      {
        path: "/setup",
        element: <RoutineSetup />,
      },
      {
        path: "/schedule",
        element: <CoursicleSchedule />,
      },
      {
        path: "/timeline",
        element: <MorningTimeline />,
      },
      {
        path: "/notification",
        element: <TrafficNotification />,
      },
      {
        path: "/reminder",
        element: <MorningReminder />,
      },
    ],
  },
]);
