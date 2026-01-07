import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Suspense } from "react"

import { TemplatesService } from "@/client"
import AddEmailTemplate from "@/components/Admin/EmailTemplates/AddEmailTemplate"
import { columns } from "@/components/Admin/EmailTemplates/columns"
import { DataTable } from "@/components/Common/DataTable"

function getTemplatesQueryOptions() {
  return {
    queryFn: () => TemplatesService.readTemplates({ skip: 0, limit: 100 }),
    queryKey: ["email-templates"],
  }
}

export const Route = createFileRoute("/_layout/admin/_admin-only/emails/templates/")({
  component: EmailTemplates,
  head: () => ({
    meta: [
      {
        title: "Email Templates - Admin",
      },
    ],
  }),
})

function TemplatesTableContent() {
  const { data: templates } = useSuspenseQuery(getTemplatesQueryOptions())
  return <DataTable columns={columns} data={templates.data} />
}

function TemplatesTable() {
  return (
    <Suspense fallback={<div>Loading templates...</div>}>
      <TemplatesTableContent />
    </Suspense>
  )
}

function EmailTemplates() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Email Templates</h1>
          <p className="text-muted-foreground">
            Manage email templates for system notifications
          </p>
        </div>
        <AddEmailTemplate />
      </div>
      <TemplatesTable />
    </div>
  )
}
