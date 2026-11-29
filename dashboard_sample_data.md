# Dashboard Sample Data

This sample illustrates dashboard metrics and chart fields. The dashboard currently reads real records from `data/summaries.db`; importing this CSV into Batch Summarization will not add these metric-only rows to dashboard history. To populate the dashboard, summarize and save articles in the app, or use the demo display when history is empty.

## Copy and paste CSV

```csv
created_at,title,model,original_words,summary_words,duration_seconds
2026-11-25T09:00:00+05:30,City expands electric bus service,facebook/bart-large-cnn,860,108,18.4
2026-11-24T11:30:00+05:30,Researchers report coastal restoration gains,sshleifer/distilbart-cnn-6-6,1240,146,12.7
2026-11-23T14:15:00+05:30,Central bank holds rates steady,google/flan-t5-base,710,92,16.2
2026-11-21T10:45:00+05:30,New rules target single-use packaging,facebook/bart-large-cnn,1030,131,20.1
2026-11-19T16:20:00+05:30,Hospitals test shared patient records,sshleifer/distilbart-cnn-6-6,940,118,13.6
```

The `model` values match the three pretrained transformer choices. `original_words` and `summary_words` drive the comparison and compression charts.
