from pages import SummaryPage


def test_rediff(summary_page: SummaryPage):
    summary_page.rediff()
    assert summary_page.shows_recent_generation_time()


def test_refetch(summary_page: SummaryPage):
    summary_page.refetch()
    assert summary_page.shows_recent_generation_time()
