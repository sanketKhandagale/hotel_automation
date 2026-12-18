class NoticeManager:

    def __init__(self):
        self.notices = []

    def add_notice(self, notice):

        self.notices.append(notice)

        print("NEW NOTICE RECEIVED:")
        print(notice)

    def get_pending_notices(self):
        return self.notices

    def clear_notice(self, notice):
        if notice in self.notices:
            self.notices.remove(notice)