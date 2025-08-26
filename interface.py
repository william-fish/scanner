import requests
import os
import json
import zipfile
import shutil
import traceback

class DataCollector(object):
    def __init__(self, base_url=None, save_folder=None, cookie=None):
        if not base_url:
            print('没有设置数据来源地址')
            raise Exception('InnerError')
        self.url = base_url
        # self.account = 'zhengweiling@datagrand.com'
        # self.password = 'd6d46c82af39d055555c4b0bc8b895df'
        self.cookie = cookie
        self.account = 'admin@bankcomm.com'
        self.password = 'b399c81caa9a7f523863ecf17508491e'
        self.token = ''
        self.app_list = {}
        self.download_urls = {}
        self.get_versions()
        self.get_token()
        self.get_app_list()
        self.get_file_list()
        # 设置保存路径
        if save_folder:
            self.save_folder = save_folder
        else:
            # 默认保存路径
            self.save_folder = os.path.join(os.path.expanduser('~'), 'code_scanner', 'data')
        
        # 确保保存目录存在
        os.makedirs(self.save_folder, exist_ok=True)

    def get_versions(self):
        try:
            if not self.cookie:
                print('没有设置cookie，无法获取流程版本')
                raise Exception('InnerError')
            print('开始获取流程版本')
            print('获取appList流程数据')
            url = "http://rpa.bankcomm.com/core/appManage/appList"

            payload = {
                "pageNo": 1,
                "pageSize": 10000,
                "orgCode": [],
                "statusList": [2, 3],
                "orgCodeTrees": []
            }
            headers = {
                "content-type": "application/json"
            }

            response = requests.request("POST", url, json=payload, headers=headers)
            res = response.json().get('data', {}).get('list', [])
            if not res:
                print('appList获取流程数据为空')
                raise Exception('InnerError')
            print(f'获取到{len(res)}个流程数据')
            print('获取流程版本信息')
            for item in res:
                if item.get('vendorName') != "DataGrand RPA":
                    continue
                if not item.get('rpaCode'):
                    continue
                rpa_code = item.get('rpaCode')
                sub_headers = {
                    "COOKIE": self.cookie
                }
                sub_response = requests.request("GET", f'http://rpa.bankcomm.com/admin/appManage/myAppDetail/{rpa_code}', headers=sub_headers).json()
                if sub_response.get('data', {}).get('programId'):
                    data = sub_response.get('data', {})
                    print(data['programId'])
                    app_name = data.get('programId').split('@')[0]
                    app_version = data.get('programId').split('@')[-1]
                    self.app_list[app_name] = {
                        'appId': '',
                        'version': app_version
                    }
            print(f'获取到{len(self.app_list)}个流程版本信息')
            return True
        except Exception as e:
            print(traceback.format_exc())
            print('获取流程版本失败', e)
            raise Exception('InnerError')

    def get_token(self):
        try:
            print('开始获取产品token')
            captchaId = requests.get(f'{self.url}/v3/captcha/create').json().get('result', {}).get('captchaId')
            params = {
                'selfHandled': 'yes',
            }

            files = {
                'accountEmail': (None, self.account),
                'password': (None, self.password),
                'captchaId': (None, captchaId),
                'captchaSolution': (None, 'undefined'),
            }

            response = requests.post(f'{self.url}/v3/token', params=params, files=files)
            if response.json().get('result'):
                print('获取产品token成功')
                self.token = response.json().get('result').get('token')
                self.tenant = response.json().get('result').get('tenants')[0]['tenantId']
                return True
            print('获取产品token失败')
            raise Exception('InnerError')
        except Exception as e:
            print(traceback.format_exc())
            print('获取产品token失败', e)
            raise Exception('InnerError')
        
    def get_app_list(self):
        try:
            if not self.token:
                print('没有token，无法获取流程列表')
                raise Exception('InnerError')
            print('开始获取流程列表')
            headers = {
                'authorization': f'Bearer {self.token}',
                'x-tenant': self.tenant,
            }

            params = {
                'page': '0',
                'perPage': '99999999',
            }

            response = requests.get(f'{self.url}/v3/front/apps', params=params, headers=headers)
            if response.json().get('result'):
                proc_count = 0
                print(f'获取流程列表成功，开始处理')
                for item in response.json().get('result').get('items'):
                    if self.app_list.get(item.get('appName')):
                        self.app_list[item.get('appName')]['appId'] = item.get('appId')
                        proc_count += 1
                print(f'处理完成，获取到{proc_count}个流程包地址')
                return True
            print('获取流程列表失败')
            raise Exception('InnerError')
        except Exception as e:
            print(traceback.format_exc())
            print('获取流程列表失败', e)
            raise Exception('InnerError')

    def get_download_url(self, app_id='', version=''):
        try:
            headers = {
                'authorization': f'Bearer {self.token}',
                    'x-tenant': self.tenant,
            }

            params = {
                'version': version,
                # 'page': '0',
                # 'perPage': '0',
            }

            response = requests.get(
                    f'{self.url}/v3/front/apps/{app_id}/versions',
                params=params,
                headers=headers,
            )
            if response.json().get('result'):
                for item in response.json().get('result').get('items'):
                    return f"{self.url}/{item.get('downloadUrl')}"
            return ''
        except Exception as e:
            raise e
    
    def get_file_list(self):
        try:
            print('开始获取流程包地址')
            proc_count = 0
            for app_name, app_info in self.app_list.items():
                download_url = self.get_download_url(app_info.get('appId'), app_info.get('version'))
                if download_url:
                    self.download_urls[app_name] = download_url
                    proc_count += 1
                else:
                    self.download_urls[app_name] = ''
            print(f'获取到{proc_count}个流程包地址')
            return True
        except Exception as e:
            print(traceback.format_exc())
            print('获取流程包地址失败', e)
            raise Exception('InnerError')
            
    # def save_data(self, data, filename):
    #     """保存数据到指定路径"""
    #     try:
    #         file_path = os.path.join(self.save_folder, filename)
    #         with open(file_path, 'w', encoding='utf-8') as f:
    #             json.dump(data, f, ensure_ascii=False, indent=2)
    #         print(f"数据已保存到: {file_path}")
    #         return True
    #     except Exception as e:
    #         print(f"保存数据失败: {e}")
    #         raise Exception('InnerError')
            
    def download_and_process_apps(self):
        """下载并处理应用数据"""
        try:
            print("=" * 60)
            print(f"开始下载和处理应用数据")
            print(f"保存路径: {self.save_folder}")
            print(f"应用数量: {len(self.download_urls)}")
            print("=" * 60)
            
            total_apps = len(self.download_urls)
            current_app = 0
            
            for app_name, download_url in self.download_urls.items():
                current_app += 1
                print("-" * 40)
                print(f"\n[{current_app}/{total_apps}] 处理应用: {app_name}")
                
                if not download_url:
                    print(f"  ⚠️  跳过 {app_name}: 无下载链接")
                    continue
                    
                # 创建应用文件夹
                app_folder = os.path.join(self.save_folder, app_name)
                os.makedirs(app_folder, exist_ok=True)
                print(f"  📁 创建应用文件夹: {app_folder}")
                
                # 下载压缩包
                zip_path = os.path.join(app_folder, f"{app_name}.zip")
                print(f"  ⬇️  开始下载压缩包...")
                print(f"     下载地址: {download_url}")
                
                try:
                    response = requests.get(download_url, stream=True)
                    response.raise_for_status()
                    
                    with open(zip_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    print(f"  ✅ 压缩包下载完成: {zip_path}")
                    
                    # 解压压缩包
                    print(f"  📦 开始解压压缩包...")
                    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                        zip_ref.extractall(app_folder)
                    print(f"  ✅ 压缩包解压完成")
                    
                    # 删除压缩包
                    os.remove(zip_path)
                    print(f"  🗑️  压缩包已删除")
                    
                    # 清理文件夹，处理多余层级并只保留第一层的py文件
                    print(f"  🧹 开始清理文件夹...")
                    self._clean_app_folder(app_folder)
                    
                    print(f"  ✅ 应用 {app_name} 处理完成")
                    print("-" * 40)    
                except Exception as e:
                    print(f"  ❌ 处理应用 {app_name} 时出错: {e}")
                    # 清理失败的文件夹
                    if os.path.exists(app_folder):
                        shutil.rmtree(app_folder)
                        print(f"  🗑️  已清理失败的文件夹")
                    continue
            
            print("\n" + "=" * 60)
            print("🎉 所有应用处理完成")
            print("=" * 60)
            return True
            
        except Exception as e:
            print(f"\n❌ 下载和处理应用数据失败: {e}")
            raise Exception('InnerError')
            
    def get_folder_list(self):
        """获取文件夹列表"""
        try:
            # 根据应用列表生成文件夹路径
            folder_list = []
            for app_name in self.app_list.keys():
                # 返回保存路径中的应用文件夹
                folder_path = os.path.join(self.save_folder, app_name)
                folder_list.append(folder_path)
                
            return folder_list
        except Exception as e:
            print(f"获取文件夹列表失败: {e}")
            return []
    
    def _clean_app_folder(self, app_folder):
        """清理应用文件夹，处理多余层级并只保留第一层的py文件，删除element_dict_.py"""
        try:
            print(f"     清理文件夹: {app_folder}")
            
            # 获取文件夹中的所有项目
            items = os.listdir(app_folder)
            print(f"     发现 {len(items)} 个项目")
            
            # 查找第一个层级的文件夹（压缩包解压后的文件夹）
            target_folder = None
            for item in items:
                item_path = os.path.join(app_folder, item)
                if os.path.isdir(item_path):
                    target_folder = item_path
                    print(f"     找到目标文件夹: {item}")
                    break
            
            if target_folder:
                # 获取目标文件夹中的内容
                target_items = os.listdir(target_folder)
                print(f"     目标文件夹中有 {len(target_items)} 个项目")
                
                # 筛选出Python文件
                py_files_in_target = [f for f in target_items if f.endswith('.py')]
                if py_files_in_target:
                    print(f"     找到Python文件: {py_files_in_target}")
                    
                    # 直接移动Python文件到app_folder
                    moved_files = 0
                    for py_file in py_files_in_target:
                        if py_file != 'element_dict_.py':  # 跳过element_dict_.py
                            source_path = os.path.join(target_folder, py_file)
                            dest_path = os.path.join(app_folder, py_file)
                            
                            if os.path.exists(dest_path):
                                os.remove(dest_path)
                            
                            shutil.move(source_path, dest_path)
                            moved_files += 1
                    
                    print(f"     移动了 {moved_files} 个Python文件")
                
                # 删除整个target_folder
                shutil.rmtree(target_folder)
                print(f"     已删除多余文件夹: {target_folder}")
            
            # 最终结果
            final_items = os.listdir(app_folder)
            py_files = [f for f in final_items if f.endswith('.py')]
            print(f"     清理完成，剩余 {len(py_files)} 个py文件: {py_files}")
            
        except Exception as e:
            print(f"     ❌ 清理文件夹时出错: {e}")