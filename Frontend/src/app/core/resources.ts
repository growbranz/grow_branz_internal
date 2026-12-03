export interface RowAction { label: string; kind: 'post'|'link'|'download'; path?: string; url?: string; prompt?: string; ext?: string }
export interface Field { key: string; label: string; type: 'password'|'text'|'number'|'date'|'datetime-local'|'email'|'textarea'|'select'|'fk'|'items'|'checkbox';
  options?: string[]; fk?: { ep: string; label: string }; required?: boolean; }
export interface Resource { title: string; path: string; ep: string; columns: string[]; fields: Field[]; filter?: { key: string; options: string[] };
  noCreate?: boolean; noEdit?: boolean; noDelete?: boolean;
  export?: { name: string; label: string }[]; rowActions?: RowAction[]; calendar?: { dateKey: string; titleKey: string }; }
const S = (...o: string[]) => o;
const PRI = S('Low','Medium','High','Critical'), GST = S('Not Started','In Progress','On Hold','Completed');

export const MODULES: Record<string, { label: string; icon: string; color: string; resources: Resource[]; pending?: string }> = {
  personal: { label: 'Personal', icon: '🧑', color: '#22c55e', resources: [
    { title: 'Goals', path: 'goals', ep: 'personal/goals', columns: ['title','priority','progress','status','target_date'], filter: { key: 'status', options: GST },
      fields: [{key:'title',label:'Title',type:'text',required:true},{key:'description',label:'Description',type:'textarea'},{key:'start_date',label:'Start date',type:'date'},{key:'target_date',label:'Target date',type:'date'},{key:'priority',label:'Priority',type:'select',options:PRI},{key:'progress',label:'Progress %',type:'number'},{key:'status',label:'Status',type:'select',options:GST}] },
    { title: 'Yearly Goals', path: 'yearly-goals', ep: 'personal/yearly-goals', columns: ['title','year','progress','status'],
      fields: [{key:'title',label:'Title',type:'text',required:true},{key:'year',label:'Year',type:'number',required:true},{key:'target',label:'Measurable target',type:'text'},{key:'description',label:'Description',type:'textarea'},{key:'progress',label:'Progress %',type:'number'},{key:'status',label:'Status',type:'select',options:GST}] },
    { title: 'Monthly Goals', path: 'monthly-goals', ep: 'personal/monthly-goals', columns: ['title','year','month','progress','status'],
      fields: [{key:'title',label:'Title',type:'text',required:true},{key:'year',label:'Year',type:'number',required:true},{key:'month',label:'Month (1-12)',type:'number',required:true},{key:'yearly_goal',label:'Yearly goal',type:'fk',fk:{ep:'personal/yearly-goals',label:'title'}},{key:'progress',label:'Progress %',type:'number'},{key:'status',label:'Status',type:'select',options:GST}] },
    { title: 'Weekly Planner', path: 'weekly-tasks', ep: 'personal/weekly-tasks', columns: ['title','date','priority','status'], filter: { key: 'status', options: S('To Do','In Progress','Completed','Cancelled') },
      fields: [{key:'title',label:'Title',type:'text',required:true},{key:'date',label:'Date',type:'date',required:true},{key:'priority',label:'Priority',type:'select',options:PRI},{key:'status',label:'Status',type:'select',options:S('To Do','In Progress','Completed','Cancelled')},{key:'goal',label:'Goal',type:'fk',fk:{ep:'personal/goals',label:'title'}},{key:'description',label:'Description',type:'textarea'}] },
    { title: 'Job Tracker', path: 'job-applications', ep: 'personal/job-applications', columns: ['company','title','status','applied_date','follow_up_date'], filter: { key: 'status', options: S('Interested','Applied','Shortlisted','Interview Scheduled','Technical Round','HR Round','Selected','Rejected','On Hold') },
      fields: [{key:'company',label:'Company',type:'text',required:true},{key:'title',label:'Job title',type:'text',required:true},{key:'location',label:'Location',type:'text'},{key:'work_mode',label:'Work mode',type:'text'},{key:'url',label:'Job URL',type:'text'},{key:'expected_ctc',label:'Expected CTC',type:'number'},{key:'applied_date',label:'Applied date',type:'date'},{key:'recruiter_name',label:'Recruiter',type:'text'},{key:'recruiter_email',label:'Recruiter email',type:'email'},{key:'follow_up_date',label:'Follow-up date',type:'date'},{key:'interview_date',label:'Interview',type:'datetime-local'},{key:'status',label:'Status',type:'select',options:S('Interested','Applied','Shortlisted','Interview Scheduled','Technical Round','HR Round','Selected','Rejected','On Hold')},{key:'notes',label:'Notes',type:'textarea'}] },
    { title: 'Dream Companies', path: 'dream-companies', ep: 'personal/dream-companies', columns: ['name','website'],
      fields: [{key:'name',label:'Name',type:'text',required:true},{key:'website',label:'Website',type:'text'},{key:'notes',label:'Notes',type:'textarea'}] },
    { title: 'Income & Expenses', path: 'expenses', ep: 'personal/expenses', columns: ['kind','category','amount','date','description'], filter: { key: 'kind', options: S('income','expense') },
      fields: [{key:'kind',label:'Type',type:'select',options:S('income','expense'),required:true},{key:'category',label:'Category',type:'text',required:true},{key:'amount',label:'Amount',type:'number',required:true},{key:'date',label:'Date',type:'date',required:true},{key:'description',label:'Description',type:'text'}] },
    { title: 'Assets & Investments', path: 'assets', ep: 'personal/assets', columns: ['kind','name','amount','date'], filter: { key: 'kind', options: S('asset','saving','investment') },
      fields: [{key:'kind',label:'Type',type:'select',options:S('asset','saving','investment'),required:true},{key:'name',label:'Name',type:'text',required:true},{key:'amount',label:'Amount',type:'number',required:true},{key:'date',label:'Date',type:'date',required:true},{key:'description',label:'Description',type:'text'}] },
  ]},
  crm: { label: 'Business (CRM)', icon: '💼', color: '#3b82f6', resources: [
    { title: 'Leads', path: 'leads', ep: 'crm/leads', columns: ['name','company','status','follow_up_date','estimated_budget'], filter: { key: 'status', options: S('New','Contacted','Qualified','Proposal Sent','Negotiation','Converted','Lost') },
      fields: [{key:'name',label:'Name',type:'text',required:true},{key:'company',label:'Company',type:'text'},{key:'email',label:'Email',type:'email'},{key:'phone',label:'Phone',type:'text'},{key:'service',label:'Required service',type:'text'},{key:'source',label:'Source',type:'text'},{key:'estimated_budget',label:'Estimated budget',type:'number'},{key:'follow_up_date',label:'Follow-up date',type:'date'},{key:'status',label:'Status',type:'select',options:S('New','Contacted','Qualified','Proposal Sent','Negotiation','Converted','Lost')},{key:'notes',label:'Notes',type:'textarea'}] },
    { title: 'Customers', path: 'customers', ep: 'crm/customers', columns: ['name','company','email','phone','status'], filter: { key: 'status', options: S('active','inactive') },
      fields: [{key:'name',label:'Name',type:'text',required:true},{key:'company',label:'Company',type:'text'},{key:'email',label:'Email',type:'email',required:true},{key:'phone',label:'Phone',type:'text'},{key:'website',label:'Website',type:'text'},{key:'address',label:'Address',type:'textarea'},{key:'gst_number',label:'GST number',type:'text'},{key:'status',label:'Status',type:'select',options:S('active','inactive')}] },
    { title: 'Quotations', path: 'quotations', ep: 'crm/quotations', columns: ['number','customer','status','valid_until','grand_total'], filter: { key: 'status', options: S('Draft','Sent','Approved','Rejected','Expired') },
      fields: [{key:'customer',label:'Customer',type:'fk',fk:{ep:'crm/customers',label:'name'},required:true},{key:'discount',label:'Discount',type:'number'},{key:'tax_percent',label:'Tax %',type:'number'},{key:'valid_until',label:'Valid until',type:'date'},{key:'status',label:'Status',type:'select',options:S('Draft','Sent','Approved','Rejected','Expired')},{key:'terms',label:'Terms',type:'textarea'},{key:'items',label:'Line items',type:'items'}] },
    { title: 'Invoices', path: 'invoices', ep: 'crm/invoices', noDelete: true, columns: ['number','customer','status','due_date','grand_total','balance'], filter: { key: 'status', options: S('Draft','Sent','Partially Paid','Paid','Overdue','Cancelled') },
      fields: [{key:'customer',label:'Customer',type:'fk',fk:{ep:'crm/customers',label:'name'},required:true},{key:'quotation',label:'Quotation',type:'fk',fk:{ep:'crm/quotations',label:'number'}},{key:'discount',label:'Discount',type:'number'},{key:'tax_percent',label:'Tax %',type:'number'},{key:'due_date',label:'Due date',type:'date'},{key:'status',label:'Status',type:'select',options:S('Draft','Sent','Partially Paid','Paid','Overdue','Cancelled')},{key:'items',label:'Line items',type:'items'}] },
    { title: 'Payments', path: 'payments', ep: 'crm/payments', noEdit: true, noDelete: true, columns: ['invoice','amount','date','method','reference'],
      fields: [{key:'invoice',label:'Invoice',type:'fk',fk:{ep:'crm/invoices',label:'number'},required:true},{key:'amount',label:'Amount',type:'number',required:true},{key:'date',label:'Date',type:'date'},{key:'method',label:'Method',type:'text'},{key:'reference',label:'Reference',type:'text'}] },
  ]},
  marketing: { label: 'Digital Marketing', icon: '📣', color: '#f59e0b', resources: [] },
  settings: { label: 'General Settings', icon: '⚙️', color: '#ef4444', resources: [] },
};

const find = (m: string, p: string) => MODULES[m].resources.find(r => r.path === p)!;
const PLAT = S('Facebook','Instagram','LinkedIn','Other'), CT = S('Post','Reel','Story','Carousel','Video');
const CST = S('Idea','Content Pending','Design In Progress','Review','Approved','Scheduled','Published','Cancelled');
const num = (key: string, label: string): Field => ({ key, label, type: 'number' });

// ---- exports / extra actions on existing resources ----
find('personal','expenses').export = [{ name: 'personal-expenses', label: 'Expenses' }];
find('personal','goals').export = [{ name: 'personal-goals', label: 'Goals' }];
find('personal','weekly-tasks').export = [{ name: 'personal-tasks', label: 'Tasks' }];
find('personal','weekly-tasks').calendar = { dateKey: 'date', titleKey: 'title' };
find('personal','job-applications').export = [{ name: 'personal-jobs', label: 'Jobs' }];
find('crm','leads').export = [{ name: 'crm-leads', label: 'Leads' }];
find('crm','leads').rowActions = [{ label: 'Convert', kind: 'post', path: 'convert' }];
find('crm','customers').export = [{ name: 'crm-customers', label: 'Customers' }];
find('crm','quotations').columns = ['number','customer_name','status','valid_until','grand_total'];
find('crm','quotations').export = [{ name: 'crm-quotations', label: 'Quotations' }];
find('crm','quotations').rowActions = [{ label: 'PDF', kind: 'download', url: 'crm/quotations/:id/pdf/', ext: 'pdf' }];
find('crm','invoices').columns = ['number','customer_name','status','due_date','grand_total','balance'];
find('crm','invoices').export = [{ name: 'crm-invoices', label: 'Invoices' }];
find('crm','invoices').rowActions = [{ label: 'PDF', kind: 'download', url: 'crm/invoices/:id/pdf/', ext: 'pdf' }];
find('crm','payments').columns = ['invoice_number','amount','date','method','reference'];
find('crm','payments').export = [{ name: 'crm-payments', label: 'Payments' }, { name: 'crm-revenue', label: 'Revenue' }];
MODULES['crm'].resources.splice(2, 0, { title: 'Contacts', path: 'contacts', ep: 'crm/contacts', columns: ['name','company','email','phone','designation'],
  fields: [{key:'name',label:'Name',type:'text',required:true},{key:'company',label:'Company',type:'text'},{key:'email',label:'Email',type:'email'},{key:'phone',label:'Phone',type:'text'},{key:'designation',label:'Designation',type:'text'},{key:'customer',label:'Customer',type:'fk',fk:{ep:'crm/customers',label:'name'}},{key:'lead',label:'Lead',type:'fk',fk:{ep:'crm/leads',label:'name'}},{key:'address',label:'Address',type:'textarea'},{key:'notes',label:'Notes',type:'textarea'}] });

// ---- Digital Marketing ----
MODULES['marketing'].resources.push(
 { title: 'Marketing Clients', path: 'clients', ep: 'marketing/clients', columns: ['customer_name','package','monthly_amount','status','start_date','end_date'], filter: { key: 'status', options: S('Active','Paused','Ended') },
   rowActions: [{ label: 'Report XLSX', kind: 'download', url: 'reports/mkt-client-monthly/?client=:id&file=xlsx', prompt: 'Month (YYYY-MM)', ext: 'xlsx' }, { label: 'Report PDF', kind: 'download', url: 'reports/mkt-client-monthly/?client=:id&file=pdf', prompt: 'Month (YYYY-MM)', ext: 'pdf' }],
   fields: [{key:'customer',label:'CRM customer',type:'fk',fk:{ep:'crm/customers',label:'name'},required:true},{key:'package',label:'Package',type:'text'},num('monthly_amount','Monthly amount'),{key:'start_date',label:'Start date',type:'date'},{key:'end_date',label:'End date',type:'date'},{key:'platforms',label:'Platforms (comma separated)',type:'text'},{key:'status',label:'Status',type:'select',options:S('Active','Paused','Ended')},{key:'notes',label:'Notes',type:'textarea'}] },
 { title: 'Content Calendar', path: 'content', ep: 'marketing/content', columns: ['planned_date','client_name','platform','content_type','title','status'], filter: { key: 'status', options: CST },
   calendar: { dateKey: 'planned_date', titleKey: 'title' }, export: [{ name: 'mkt-content', label: 'Content' }, { name: 'mkt-performance', label: 'Performance' }],
   fields: [{key:'client',label:'Client',type:'fk',fk:{ep:'marketing/clients',label:'customer_name'},required:true},{key:'platform',label:'Platform',type:'select',options:PLAT},{key:'content_type',label:'Content type',type:'select',options:CT},{key:'title',label:'Title',type:'text',required:true},{key:'planned_date',label:'Planned date',type:'date',required:true},{key:'published_date',label:'Published date',type:'date'},{key:'status',label:'Status',type:'select',options:CST},{key:'post_url',label:'Post URL',type:'text'},{key:'caption',label:'Caption',type:'textarea'},{key:'description',label:'Description',type:'textarea'},{key:'remarks',label:'Remarks',type:'textarea'},num('reach','Reach'),num('impressions','Impressions'),num('likes','Likes'),num('comments','Comments'),num('shares','Shares'),num('saves','Saves'),num('video_views','Video views')] },
 { title: 'Paid Campaigns', path: 'campaigns', ep: 'marketing/campaigns', columns: ['name','client_name','platform','status','budget','actual_spend','leads_generated'], filter: { key: 'status', options: S('Planned','Active','Paused','Completed','Cancelled') },
   export: [{ name: 'mkt-campaigns', label: 'Campaigns' }, { name: 'mkt-ad-expenses', label: 'Ad expenses' }],
   fields: [{key:'name',label:'Campaign name',type:'text',required:true},{key:'client',label:'Client',type:'fk',fk:{ep:'marketing/clients',label:'customer_name'},required:true},{key:'platform',label:'Platform',type:'select',options:PLAT},{key:'objective',label:'Objective',type:'text'},{key:'start_date',label:'Start date',type:'date'},{key:'end_date',label:'End date',type:'date'},num('budget','Budget'),num('actual_spend','Actual spend'),{key:'status',label:'Status',type:'select',options:S('Planned','Active','Paused','Completed','Cancelled')},num('leads_generated','Leads generated'),{key:'remarks',label:'Remarks',type:'textarea'}] },
);

// ---- General Settings ----
MODULES['settings'].resources.push(
 { title: 'Users', path: 'users', ep: 'users', noDelete: true, columns: ['username','email','role','is_active','last_login'], filter: { key: 'role', options: S('owner','employee','personal') },
   rowActions: [{ label: 'Activate', kind: 'post', path: 'activate' }, { label: 'Deactivate', kind: 'post', path: 'deactivate' }, { label: 'Permissions', kind: 'link', url: '/settings/permissions/:id' },
     { label: 'Reset password', kind: 'post', path: 'reset-password', prompt: 'New password (min 8 chars)' }],
   fields: [{key:'username',label:'Username',type:'text',required:true},{key:'email',label:'Email',type:'email'},{key:'first_name',label:'First name',type:'text'},{key:'last_name',label:'Last name',type:'text'},{key:'role',label:'Role',type:'select',options:S('employee','owner','personal')},{key:'is_active',label:'Active',type:'checkbox'},{key:'password',label:'Password (blank = keep)',type:'password'}] },
 { title: 'Audit Logs', path: 'audit-logs', ep: 'audit-logs', noCreate: true, noEdit: true, noDelete: true, columns: ['created_at','username','action','module','model','detail'], fields: [] },
);
