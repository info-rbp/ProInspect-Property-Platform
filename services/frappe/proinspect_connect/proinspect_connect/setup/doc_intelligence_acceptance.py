"""Exercise the guarded upstream app on the isolated synthetic site only."""


def run():
    import frappe
    from doc_intelligence.doc_intelligence import api, llm_engine
    from doc_intelligence.doc_intelligence.doctype.ai_document.ai_document import process_document
    from frappe.utils import now_datetime

    if frappe.local.site != 'test-ci.localhost':
        raise RuntimeError('Disposable acceptance site only')

    def denied(call):
        try:
            call()
        except frappe.PermissionError:
            return
        raise AssertionError('Expected permission denial')

    def require(ok, label):
        if not ok:
            raise AssertionError(label)

    frappe.set_user('Administrator')
    owner, other = 'pi-doc-owner@example.test', 'pi-doc-other@example.test'
    for email in (owner, other):
        frappe.get_doc(dict(doctype='User', email=email, first_name='Synthetic CI', send_welcome_email=0,
                            user_type='System User')).insert().add_roles('Doc Intelligence User')
    now = now_datetime()
    # Bypass controller only to seed two synthetic immutable read fixtures on the disposable site.
    # No file exists at these sentinel references and nothing may process them.
    for name, user in [('pi-ci-owner-doc', owner), ('pi-ci-other-doc', other)]:
        frappe.get_doc(dict(doctype='AI Document', name=name, title='Synthetic CI fixture',
                            owner=user, creation=now, modified=now, modified_by='Administrator',
                            file_attachment='/private/files/pi-ci-not-a-real-file', status='Ready',
                            raw_text='Synthetic text only')).db_insert()
    frappe.set_user(owner)
    denied(lambda: api.get_document('pi-ci-owner-doc'))
    frappe.conf['proinspect_doc_intelligence_read_enabled'] = True
    try:
        require(api.get_document('pi-ci-owner-doc')['name'] == 'pi-ci-owner-doc', 'Own record read')
        denied(lambda: api.get_document('pi-ci-other-doc'))
        denied(lambda: frappe.get_doc('AI Document','pi-ci-other-doc').check_permission('read'))
        require(api.list_documents()['total'] == 1, 'Owner-scoped list count')
        require(api.get_document_stats()['total'] == 1, 'Owner-scoped statistics')
        denied(lambda: api.upload_document('bad','Document','/private/files/other'))
        denied(lambda: api.ask_document('pi-ci-owner-doc','synthetic question'))
        denied(lambda: api.create_entity_doc('Item', {'item_name':'Synthetic'}))
        denied(lambda: api._create_item('Synthetic'))
        denied(lambda: llm_engine.llm_call('synthetic no provider'))
        denied(lambda: process_document('pi-ci-owner-doc'))
        frappe.set_user('Guest')
        denied(api.list_documents)
    finally:
        frappe.conf.pop('proinspect_doc_intelligence_read_enabled', None)
        frappe.set_user('Administrator')
    frappe.db.commit()
    print('DOC_INTELLIGENCE_ACCEPTANCE: owner-only reads, count isolation, provider and mutations denied')
