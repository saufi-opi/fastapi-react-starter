import type { ColumnDef } from "@tanstack/react-table"
import { format } from "date-fns"

import type { EmailTemplatePublic } from "@/client"
import { EmailTemplateActionsMenu } from "./EmailTemplateActionsMenu"

export const columns: ColumnDef<EmailTemplatePublic>[] = [
  {
    accessorKey: "name",
    header: "Name",
    cell: ({ row }) => (
      <div className="flex flex-col">
        <span className="font-medium">{row.original.name}</span>
        <span className="text-xs text-muted-foreground">
          {row.original.slug}
        </span>
      </div>
    ),
  },
  {
    accessorKey: "subject",
    header: "Subject",
    cell: ({ row }) => (
      <span className="text-muted-foreground text-sm">
        {row.original.subject}
      </span>
    ),
  },
  {
    accessorKey: "updated_at",
    header: "Last Updated",
    cell: ({ row }) => (
      <span className="text-sm">
        {format(new Date(row.original.updated_at), "MMM d, yyyy")}
      </span>
    ),
  },
  {
    id: "actions",
    header: () => <span className="sr-only">Actions</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <EmailTemplateActionsMenu template={row.original} />
      </div>
    ),
  },
]
