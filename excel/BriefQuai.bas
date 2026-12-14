Attribute VB_Name = "BriefQuai"
Option Explicit

' Module facultatif pour une copie .xlsm, jamais lance a l'ouverture.
Public Sub ExporterBrief()
    Dim dossier As String, f As Variant, dest As String, t As Double
    Dim s As Worksheet, q As QueryTable, occupe As Boolean
    Dim sortie As Workbook, tab As ListObject, msg As String, canal As Integer
    On Error GoTo Refus
    dossier = ThisWorkbook.Path & Application.PathSeparator
    For Each f In Array("orders.csv", "scans.csv", "labour.xlsx", "shifts.csv")
        If Len(Dir$(dossier & "data" & Application.PathSeparator & f)) = 0 Then
            Err.Raise vbObjectError + 1, , "Fichier absent : " & f
        End If
    Next f
    ThisWorkbook.RefreshAll
    Application.CalculateUntilAsyncQueriesDone
    t = Timer
    Do
        occupe = False
        For Each s In ThisWorkbook.Worksheets
            For Each q In s.QueryTables
                If q.Refreshing Then occupe = True
            Next q
        Next s
        DoEvents
        If ((Timer - t + 86400) Mod 86400) > 60 Then Err.Raise vbObjectError + 2, , "Temps depasse"
    Loop While occupe
    Application.CalculateFull
    Set s = ThisWorkbook.Worksheets("Contr" & ChrW(244) & "les")
    If Application.Count(s.Range("B6:F6")) <> 5 Then Err.Raise vbObjectError + 3, , "Controle incomplet"
    If s.Range("F6").Value2 <> 0 Or s.Range("B6").Value2 <= 0 Then Err.Raise vbObjectError + 4, , "Ecart de scans"
    Set tab = ThisWorkbook.Worksheets("Actions").ListObjects("ActionsQuai")
    If tab.ListRows.Count = 0 Then Err.Raise vbObjectError + 5, , "Aucune ligne"
    If Application.Sum(tab.ListColumns("Retard").DataBodyRange) <> ThisWorkbook.Worksheets("Brief").Range("C8").Value2 Then Err.Raise vbObjectError + 6, , "Ecart de retard"
    dest = dossier & "exports" & Application.PathSeparator & "brief_" & Format(Now, "yyyymmdd_hhnnss") & ".csv"
    If Len(Dir$(dest)) > 0 Then Err.Raise vbObjectError + 7, , "Sortie deja presente"
    Set sortie = Workbooks.Add(xlWBATWorksheet)
    sortie.Worksheets(1).Range("A1").Resize(tab.Range.Rows.Count, tab.Range.Columns.Count).Value2 = tab.Range.Value2
    sortie.SaveAs Filename:=dest, FileFormat:=xlCSVUTF8, Local:=True
    sortie.Close False
    Set sortie = Nothing
    msg = "Export termine : " & dest
    GoTo Journal
Refus:
    msg = "Blocage : " & Err.Description
    If Not sortie Is Nothing Then sortie.Close False
Journal:
    canal = FreeFile
    On Error GoTo JournalAbsent
    Open dossier & "journal_quai.log" For Append As #canal
    Print #canal, Format(Now, "yyyy-mm-dd hh:nn:ss") & " " & msg
    Close #canal
    MsgBox msg, vbInformation
    Exit Sub
JournalAbsent:
    MsgBox msg & vbCrLf & "Journal indisponible.", vbExclamation
End Sub
