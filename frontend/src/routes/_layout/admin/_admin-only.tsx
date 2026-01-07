import { createFileRoute, Outlet, redirect } from "@tanstack/react-router"

import { UsersService } from "@/client"

export const Route = createFileRoute("/_layout/admin/_admin-only")({
  component: AdminLayout,
  beforeLoad: async () => {
    try {
      const user = await UsersService.readUserMe()
      if (!user.is_superuser) {
        throw redirect({
          to: "/",
        })
      }
    } catch (error) {
      throw redirect({
        to: "/",
      })
    }
  },
})

function AdminLayout() {
  return <Outlet />
}
