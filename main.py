import os, re, subprocess

work_directory = os.path.dirname(os.path.abspath(__file__))
os.chdir(work_directory)


class Vimpy:
    """管理各种操作的类"""

    def __init__(self):
        self.cmds = ['help', 'op_fl', 'ch_ln', 'rep', 'w', 'q', 'wq', 'try_run']
        self.cmd_format = re.compile(r'(.+)(\s)?(.+)?(\s)?(.+)?')
        self.active = True
        self.file_obj = None
        self.lines = []
        self.current_line = 0
        self.help_file = 'help_file.txt'

    def run(self):
        """主程序"""
        print("Welcome to use vimpy")
        while self.active:
            cmd = input(">>")
            search_cmd = self.cmd_format.search(cmd)
            if search_cmd:
                # 获得用户的输入并将其传入处理命令的函数中
                cmds = search_cmd.groups()
                arguments = [arg for arg in cmds]
                while ' ' in arguments:
                    arguments.remove(' ')
                while None in arguments:
                    arguments.remove(None)
                # 最后得到的列表应当形如[cmd,ele1,ele2]
                self._command_process(arguments)

    def _command_process(self, argus):
        """用于处理用户命令的辅助方法"""
        if len(argus) == 1:
            # 处理无参数命令
            if argus[0] == 'q':
                self.active = False
            elif argus[0] == 'w' and self.file_obj:
                self._write_file()
            elif argus[0] == 'wq' and self.file_obj:
                self._write_and_quit()
            elif argus[0] == 'help':
                self._print_help()
            else:
                print("invalid command")
        else:
            # 处理有参数命令
            if argus[0] == 'op_fl' and len(argus) == 3:
                filename, mode = argus
                try:
                    self._open_file(filename, mode)
                except FileNotFoundError:
                    print(f"{filename} doesn't exist.")
                else:
                    self._edit_file()
            elif argus[0] == 'op_fl' and len(argus) == 2:
                filename = argus[1]
                try:
                    self._open_file(filename)
                except FileNotFoundError:
                    print(f"{filename} doesn't exist.")
            elif argus[0] == 'ch_ln' and len(argus) == 2:
                if argus[1].isdecimal():
                    self._change_line(int(argus[1]))
            elif argus[0] == 'rep' and len(argus) == 3:
                self._replace_word(argus[1], argus[2])
            elif argus[0] == 'try_run' and len(argus) == 2:
                self._try_run(argus[1])
            else:
                print("invalid command")

    def _write_file(self):
        """将编辑的文本写入文件并保存"""
        for line in self.lines:
            self.file_obj.write(line)
        self.file_obj.close()
        return

    def _write_and_quit(self):
        """保存编辑的行并退出程序"""
        for line in self.lines:
            self.file_obj.write(line)
        self.file_obj.close()
        self.active = False

    def _print_help(self):
        """打印帮助信息"""
        with open(self.help_file) as f:
            help_msg = f.read()
        print(help_msg)
        return

    def _edit_file(self):
        """编辑文件的函数，在这里完成文件的内存内编辑操作"""
        while self.active:
            line_number = 1
            for line in self.lines:
                print(f"line {line_number}:{line}")
                line_number += 1
            current_line = self.current_line
            edit_operate = input(f"current line:{current_line + 1} > ")
            if edit_operate.startswith(":"):
                edit_operate = edit_operate.lstrip(":")
                search_command = self.cmd_format.search(edit_operate)
                if search_command:
                    cmd = [c for c in search_command.groups()]
                    while ' ' in cmd:
                        cmd.remove(' ')
                    while None in cmd:
                        cmd.remove(None)
                    self._command_process(cmd)
                    continue
                else:
                    print("invalid command")
                    continue
            else:
                # 将输入视为预备写入文件的新内容
                self.lines[current_line] = edit_operate

    def _change_line(self, change_to_line):
        """更换到指定的行"""
        self.current_line = change_to_line

    def _replace_word(self, target, replace_word):
        """将self.lines中所有target全部更换为replace_word"""
        self.lines = [line.replace(target, replace_word) for line in self.lines]

    def _open_file(self, filename, mode='r'):
        self.file_obj = open(filename, mode)
        self.lines = self.file_obj.readlines()

    @staticmethod
    def _try_run(need2run):
        """尝试用python运行need2run，need2run应当是.py文件"""
        if need2run.endswith('.py'):
            print("start run sub process...")
            print("fellow is the outputs of sub process".center(15, '-'))
            running = subprocess.Popen(['python', need2run])
            exit_code = running.wait()
            print('sub process end'.center(15, '-'))
            print(f'exit code:{exit_code}')
        else:
            print("this file isn't .py file")


if __name__ == "__main__":
    vpy = Vimpy()
    vpy.run()
