"""Library Desk - Catalogue, borrowing and overdue books"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
from datetime import date, timedelta


def due_date(days=14):
    return (date.today() + timedelta(days=days)).isoformat()

SPEC = {'title': 'Library Desk', 'subtitle': 'Catalogue, borrowing and overdue books', 'tables': {'books': {'label': 'Books', 'display': 'title', 'columns': {'title': {'label': 'Title', 'type': 'text', 'required': True}, 'author': {'label': 'Author', 'type': 'text'}, 'isbn': {'label': 'ISBN', 'type': 'text'}, 'copies': {'label': 'Copies', 'type': 'integer', 'required': True}}}, 'members': {'label': 'Members', 'display': 'name', 'columns': {'name': {'label': 'Name', 'type': 'text', 'required': True}, 'email': {'label': 'Email', 'type': 'email'}, 'phone': {'label': 'Phone', 'type': 'text'}}}, 'loans': {'label': 'Loans', 'columns': {'book_id': {'label': 'Book', 'type': 'relation', 'relation': 'books', 'display': 'title'}, 'member_id': {'label': 'Member', 'type': 'relation', 'relation': 'members', 'display': 'name'}, 'borrowed': {'label': 'Borrowed', 'type': 'date'}, 'due': {'label': 'Due', 'type': 'date'}, 'returned': {'label': 'Returned', 'type': 'date'}}}}, 'stats': [{'label': 'Books', 'sql': 'SELECT COUNT(*) FROM books'}, {'label': 'Active loans', 'sql': 'SELECT COUNT(*) FROM loans WHERE returned IS NULL'}, {'label': 'Overdue', 'sql': "SELECT COUNT(*) FROM loans WHERE returned IS NULL AND due < date('now')"}], 'seed': {'books': [{'title': 'Clean Code', 'author': 'Robert C. Martin', 'isbn': '9780132350884', 'copies': 3}, {'title': 'Things Fall Apart', 'author': 'Chinua Achebe', 'isbn': '9780385474542', 'copies': 2}, {'title': 'Weep Not, Child', 'author': "Ngugi wa Thiong'o", 'isbn': '9780143026242', 'copies': 1}], 'members': [{'name': 'Aline Uwase', 'email': 'aline@example.rw', 'phone': '0788000051'}, {'name': 'Eric Niyonzima', 'email': 'eric@example.rw', 'phone': '0788000052'}], 'loans': [{'book_id': 3, 'member_id': 2, 'borrowed': '2026-11-01', 'due': '2026-11-15', 'returned': None}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    def active_loans(book_id):
        return one("SELECT COUNT(*) AS n FROM loans WHERE book_id=? AND returned IS NULL", (book_id,))["n"]


    def available(book):
        return book["copies"] - active_loans(book["id"])


    @app.route("/catalog")
    def catalog():
        books = rows("books")
        members = rows("members")
        body = "<div class='grid'>"
        for b in books:
            left = available(b)
            options = "".join("<option value='%d'>%s</option>" % (m["id"], kit.esc(m["name"])) for m in members)
            body += ("<div class='card'><h2>%s</h2><p class='muted'>%s</p><p>%d of %d available</p>"
                     "<form method='post' action='/borrow'><input type='hidden' name='book_id' value='%d'>"
                     "<select name='member_id'>%s</select><button class='btn' type='submit' style='margin-top:8px'%s>Borrow</button></form></div>") % (
                kit.esc(b["title"]), kit.esc(b["author"] or ""), left, b["copies"], b["id"], options,
                "" if left > 0 and members else " disabled")
        body += "</div>"
        return page("Catalogue", body, "Loans are due in 14 days.")


    @app.route("/borrow", methods=["POST"])
    def borrow():
        try:
            book_id = int(request.form.get("book_id", "0"))
            member_id = int(request.form.get("member_id", "0"))
        except ValueError:
            book_id, member_id = 0, 0
        book = get_row("books", book_id)
        if not book or not get_row("members", member_id):
            flash("Choose a book and a member.", "error")
        elif available(book) <= 0:
            flash("No copies available.", "error")
        else:
            insert("loans", {"book_id": book_id, "member_id": member_id, "borrowed": kit.today_iso(),
                             "due": due_date(), "returned": None})
            flash("Book borrowed. Due %s." % due_date(), "success")
        return redirect("/catalog")


    @app.route("/loans/<int:lid>/return", methods=["POST"])
    def give_back(lid):
        loan = get_row("loans", lid)
        if not loan:
            return page("Not found", "<p>Loan not found.</p>"), 404
        if loan["returned"]:
            flash("Already returned.", "error")
        else:
            execute("UPDATE loans SET returned=? WHERE id=?", (kit.today_iso(), lid))
            flash("Book returned.", "success")
        return redirect("/t/loans/")


    @app.route("/overdue")
    def overdue():
        items = query("SELECT loans.*, books.title, members.name FROM loans "
                      "JOIN books ON books.id=loans.book_id JOIN members ON members.id=loans.member_id "
                      "WHERE loans.returned IS NULL AND loans.due < date('now')")
        body = "<table><thead><tr><th>Book</th><th>Member</th><th>Due</th><th></th></tr></thead><tbody>"
        for l in items:
            body += "<tr><td>%s</td><td>%s</td><td>%s</td><td><form class='inline' method='post' action='/loans/%d/return'>"                 "<button class='btn'>Return</button></form></td></tr>" % (
                        kit.esc(l["title"]), kit.esc(l["name"]), kit.esc(l["due"]), l["id"])
        body += "</tbody></table>"
        return page("Overdue", body, "%d overdue loan(s)." % len(items))
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
